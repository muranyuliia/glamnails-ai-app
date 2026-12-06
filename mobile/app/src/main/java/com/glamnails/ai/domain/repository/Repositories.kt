package com.glamnails.ai.domain.repository

import com.glamnails.ai.domain.model.DataResult
import com.glamnails.ai.domain.model.HistoryItem
import com.glamnails.ai.domain.model.Recommendation
import com.glamnails.ai.domain.model.RecommendationInput
import kotlinx.coroutines.flow.Flow

/** Інтерфейс зовнішньої залежності (ЛР5, варіант А, вимога 3). */
interface RecommendationRepository {
    suspend fun recommend(input: RecommendationInput): DataResult<Recommendation>
    suspend fun isBackendAvailable(): Boolean
}

/** Інтерфейс локального сховища (ЛР4). */
interface HistoryRepository {
    fun observeHistory(): Flow<List<HistoryItem>>
    suspend fun getById(id: Long): HistoryItem?
    suspend fun save(input: RecommendationInput, result: Recommendation): Long
    suspend fun delete(id: Long)
    suspend fun clear()
}
