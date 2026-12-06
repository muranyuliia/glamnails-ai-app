package com.glamnails.ai.data.remote

import com.glamnails.ai.data.remote.dto.HealthResponseDto
import com.glamnails.ai.data.remote.dto.RecommendRequestDto
import com.glamnails.ai.data.remote.dto.RecommendResponseDto
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST

interface ApiService {
    @GET("health")
    suspend fun health(): Response<HealthResponseDto>

    @POST("recommend")
    suspend fun recommend(@Body body: RecommendRequestDto): Response<RecommendResponseDto>
}
