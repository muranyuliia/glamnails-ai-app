package com.glamnails.ai.data.repository

import com.glamnails.ai.data.mapper.RecommendationMapper
import com.glamnails.ai.data.remote.ApiService
import com.glamnails.ai.data.remote.dto.ErrorResponseDto
import com.glamnails.ai.domain.model.AppError
import com.glamnails.ai.domain.model.DataResult
import com.glamnails.ai.domain.model.Recommendation
import com.glamnails.ai.domain.model.RecommendationInput
import com.glamnails.ai.domain.repository.RecommendationRepository
import com.google.gson.Gson
import java.io.IOException
import java.net.SocketTimeoutException
import kotlinx.coroutines.CancellationException

/** Реальна реалізація: HTTP + JSON. UI про них не знає (ЛР5, варіант А). */
class RecommendationRepositoryImpl(
    private val api: ApiService,
    private val gson: Gson = Gson()
) : RecommendationRepository {

    override suspend fun recommend(input: RecommendationInput): DataResult<Recommendation> = try {
        val response = api.recommend(RecommendationMapper.toRequest(input))
        if (response.isSuccessful) {
            val domain = RecommendationMapper.toDomain(response.body())
            if (domain == null) {
                DataResult.Failure(AppError.Server)
            } else {
                DataResult.Success(domain)
            }
        } else {
            val error = runCatching {
                gson.fromJson(response.errorBody()?.string(), ErrorResponseDto::class.java)
            }.getOrNull()
            DataResult.Failure(RecommendationMapper.toAppError(response.code(), error))
        }
    } catch (e: CancellationException) {
        throw e
    } catch (e: SocketTimeoutException) {
        DataResult.Failure(AppError.Timeout)
    } catch (e: IOException) {
        DataResult.Failure(AppError.Network)
    } catch (e: Exception) {
        DataResult.Failure(AppError.Unknown)
    }

    override suspend fun isBackendAvailable(): Boolean = try {
        api.health().isSuccessful
    } catch (e: CancellationException) {
        throw e
    } catch (e: Exception) {
        false
    }
}
