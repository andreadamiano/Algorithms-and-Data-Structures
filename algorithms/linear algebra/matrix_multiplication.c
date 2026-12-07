#include <immintrin.h>
#include <memory.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <pmmintrin.h>
#include <sys/param.h>
#include <xmmintrin.h>
#include <immintrin.h>


#define BLOCK 256 //the size of L1 cache line 

void mat_mul(int n, int m, int p, float* M1, float* M2, float** result)
{
    for (int i=0; i < n; ++i) //row mat 1 - row result
    {
        for (int k=0; k < p; ++k) //col mat 2 - col result
        {
            for (int j=0; j < m; ++j) //col mat 1 - row mat 2
            {
                //M1 stream sequentially through the L1 cache (j steps across adjents floats in row i)
                //M2 strided jumps by p floats (fetch a cache line of 64 bytes and evicts it when p is large enough to presure the cache line)
                //result for the entire innermost loop is cached inside a register (k and i don't change)
                (*result)[k + p*i] += M1[j + i*m] * M2[k + j*p];  //accumulate
            }
            
        }
    }
}

void mat_mul_cache(int n, int m, int p, float* M1, float* M2, float** result)
{
    for (int i=0; i < n; ++i) //row mat 1 - row result
    {
        for (int j=0; j < m; ++j) //col mat 1 - row mat 2
        {
            for (int k=0; k < p; ++k) //col mat 2 - col result
            {
                //M1 for the entire innermost loop is cached inside a register (j and i don't change)
                //M2 stream sequentially through the L1 cache (k steps across adjacent floats in row j)
                //result stream sequentially through the L1 cache (k steps across adjent floats in row i)
                //M2 and result values are fetched into separate cache lines
                (*result)[k + p*i] += M1[j + i*m] * M2[k + j*p];  //accumulate
            }
            
        }
    }
}

void mat_mul_block(int n, int m, int p, float* M1, float* M2, float** result)
{
    //the idea is to divide the 2 matrices into blocks
    //this improve temporal locality, while the loop swapping technique only improves spatial locality 
    //naive loop swapping can still evict a L1 cache line early if the row size of matrix M2 is huge  
    //tiling breaks the 3 loops into smaller blocks allowing to finish the whole block while its data is still hot in cache 
    //cache lines are like a queue, they are evicted once new cache lines are fethced and the all other cache lines are saturated
    //complete all operations inside a block and only then move to the next block 

    for (int ib=0; ib < n; ib += BLOCK) //row mat 1 - row result
    {
        for (int jb=0; jb < m; jb +=  BLOCK) //col mat 1 - row mat 2
        {
            for (int kb=0; kb < p; kb += BLOCK) //col mat 2 - col result
            {
                float* M1b = &M1[ib*m + jb];
                float* M2b = &M2[jb*p + kb];
                float* M3b = &((*result)[ib*p + kb]);

                //define block size dynamically to avoid out of bound memory access 
                int m1_block = MIN(BLOCK, n - ib);
                int m2_block = MIN(BLOCK, m - jb);
                int m3_block = MIN(BLOCK, p - kb);
                

                for (int i=0; i < m1_block; ++i)  //row mat 1 block - row result block
                {
                    for (int j=0; j < m2_block; ++j) //col mat 1 block - row mat 2 block
                    {
                        for (int k=0; k < m3_block; ++k) //col mat 2 block - col result block
                        {
                            M3b[k + p*i] += M1b[j + i*m] * M2b[k + j*p];  
                        }
                    }
                }
            }
            
        }
    }
}

static inline void simd_block(int n, int m, int p, int ib, int jb, int kb, float* M1b, float* M2b, float* M3b)
{
    int vector_len = 128 / (sizeof(float) * 8); //how many floats in a 128-bit vector register 
    int m1_block = MIN(BLOCK, n - ib);
    int m2_block = MIN(BLOCK, m - jb);
    int m3_block = MIN(BLOCK, p - kb);
    
    //get floor division for leftover scalar arithmetic
    int i_vec = (m1_block / vector_len) * vector_len;
    int j_vec = (m2_block / vector_len) * vector_len;
    int k_vec = (m3_block / vector_len) * vector_len;


    for (int i=0; i + vector_len < m1_block; i += vector_len)  //row mat 1 block - row result block
    {
        for (int j=0; j + vector_len < m2_block; j += vector_len) //col mat 1 block - row mat 2 block
        {
            for (int k=0; k + vector_len < m3_block; k += vector_len) //col mat 2 block - col result block
            {
                __m128 m2 = _mm_load_ps(&M2b[k + j*p]); //load 4 cols of M2 from row j into vector m2

                for (int lane = 0; lane < vector_len; ++lane) //broadcast 4 rows of M1 into a register vector (the idea is to multiply M1 rows with M2 cols and accumulate inside M3)
                {
                    int r = i + lane;
                    __m128 m1_col = _mm_set1_ps(M1b[j + r * m]); //broadcast M1 col j row r into vector m1
                    __m128 m3 = _mm_loadu_ps(&M3b[k + r * p]); //load 4 cols of M3 from row r into vector m3
                    m3 = _mm_add_ps(_mm_mul_ps(m1_col, m2), m3); //vectorized accumulation into M3 row
                    _mm_storeu_ps(&M3b[k + r * p], m3);
                }
            }
        }
    }

    //handle tail leftovers using scalar arithmetic
    for (int i = 0; i < i_vec; ++i)
    {
        for (int j = 0; j < j_vec; ++j) 
        {
            for (int k = k_vec; k < m3_block; ++k) //scalar arithmetic for leftover of col mat 2 block - col result block
            {
                M3b[k + i*p] += M1b[j + i*m] * M2b[k + j*p];
            }
        }
    }

    for (int i = 0; i < i_vec; ++i) 
    {
        for (int j = j_vec; j < m2_block; ++j) //scalar arithmetic for leftover of col mat 1 block - row mat 2 block 
        {
            for (int k = 0; k < m3_block; ++k) 
            {
                M3b[k + i*p] += M1b[j + i*m] * M2b[k + j*p];  
            }
        }
    }

    for (int i = i_vec; i < m1_block; ++i)  //scalar arithmetic for leftover of row mat 1 block - row result block 
    {
        for (int j = 0; j < m2_block; ++j) 
        {
            for (int k = 0; k < m3_block; ++k) 
            {
                M3b[k + i*p] += M1b[j + i*m] * M2b[k + j*p];
            }
        }
    }
}

void mat_mul_simd(int n, int m, int p, float* M1, float* M2, float** result)
{
   for (int ib=0; ib < n; ib += BLOCK) //row mat 1 - row result
    {
        for (int jb=0; jb < m; jb +=  BLOCK) //col mat 1 - row mat 2
        {
            for (int kb=0; kb < p; kb += BLOCK) //col mat 2 - col result
            {
                float* M1b = &M1[ib*m + jb];
                float* M2b = &M2[jb*p + kb];
                float* M3b = &((*result)[ib*p + kb]);

                simd_block(n, m, p, ib, jb, kb, M1b, M2b, M3b);
            }
            
        }
    }
}

void print_mat(int n, int m, float* M)
{
    for (int i=0; i <n; ++i)
    {
        for (int j=0; j < m; ++j)
        {
            printf("%f ", M[j + m*i]);
        }
        printf("\n");
    }
}

void mat_lit_initialize(float* M, float* buffer, size_t buffer_len)
{
    memcpy(M, buffer, buffer_len);
}

int main()
{
    size_t n = 1000;
    size_t m = 1000;
    size_t p = 1000;
    struct timespec ts0, ts1; 

    float* M1 = (float*) malloc(n*m * sizeof(float));
    float* M2 = (float*) malloc(m*p * sizeof(float));
    float* M3 = (float*) malloc(n*p * sizeof(float));

    // // initial matrices 
    // float buffer[12] = {
    //     1.0, 2.0, 3.0, 4.0,
    //     5.0, 6.0, 7.0, 8.0,
    //     9.0, 10.0, 11.0, 12.0
    // };

    // mat_lit_initialize(M1, buffer, n*m*sizeof(float));
    // mat_lit_initialize(M2, buffer, m*p*sizeof(float));

    //naive mat mul
    //measure wall clock (not cpu clock)
    clock_gettime(CLOCK_MONOTONIC, &ts0);
    mat_mul(n, m, p, M1, M2, &M3);
    clock_gettime(CLOCK_MONOTONIC, &ts1);
    double time_spent = (double)(ts1.tv_sec - ts0.tv_sec) + (double)(ts1.tv_nsec - ts0.tv_nsec) * 1e-9;
    size_t flops = 2*m*p*n;
    printf("mat mul time: %f\n", time_spent);
    printf("flops: %ld\n", flops);
    printf("flops: %f\n", (float) flops/time_spent);
    printf("GFLOPS: %f\n", (float) flops/(time_spent * 1000000000)); 

    //loop order mat mul
    memset(M3, 0, n*p*sizeof(float)); //reinizialize result matrix
    clock_gettime(CLOCK_MONOTONIC, &ts0);
    mat_mul_cache(n, m, p, M1, M2, &M3);
    clock_gettime(CLOCK_MONOTONIC, &ts1);
    time_spent = (double)(ts1.tv_sec - ts0.tv_sec) + (double)(ts1.tv_nsec - ts0.tv_nsec) * 1e-9;
    flops = 2*m*p*n;
    printf("mat mul cache time: %f\n", time_spent);
    printf("flops: %ld\n", flops);
    printf("flops: %f\n", (float) flops/time_spent);
    printf("GFLOPS: %f\n", (float) flops/(time_spent * 1000000000));

    //tiling mat mul 
    memset(M3, 0, n*p*sizeof(float)); //reinizialize result matrix
    clock_gettime(CLOCK_MONOTONIC, &ts0);
    mat_mul_block(n, m, p, M1, M2, &M3);
    clock_gettime(CLOCK_MONOTONIC, &ts1);
    time_spent = (double)(ts1.tv_sec - ts0.tv_sec) + (double)(ts1.tv_nsec - ts0.tv_nsec) * 1e-9;
    flops = 2*m*p*n;
    printf("mat mul tile time: %f\n", time_spent);
    printf("flops: %ld\n", flops);
    printf("flops: %f\n", (float) flops/time_spent);
    printf("GFLOPS: %f\n", (float) flops/(time_spent * 1000000000));

    //simd mat mul 
    memset(M3, 0, n*p*sizeof(float)); //reinizialize result matrix
    clock_gettime(CLOCK_MONOTONIC, &ts0);
    mat_mul_simd(n, m, p, M1, M2, &M3);
    clock_gettime(CLOCK_MONOTONIC, &ts1);
    time_spent = (double)(ts1.tv_sec - ts0.tv_sec) + (double)(ts1.tv_nsec - ts0.tv_nsec) * 1e-9;
    flops = 2*m*p*n;
    printf("mat mul simd time: %f\n", time_spent);
    printf("flops: %ld\n", flops);
    printf("flops: %f\n", (float) flops/time_spent);
    printf("GFLOPS: %f\n", (float) flops/(time_spent * 1000000000));

    // print_mat(n, p, M3);
    // print_mat(n, m, M1);
    // print_mat(m, p, M2);
}