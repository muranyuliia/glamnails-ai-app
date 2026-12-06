package com.glamnails.ai.data.repository

import com.glamnails.ai.data.local.HistoryDao
import com.glamnails.ai.data.local.HistoryEntity
import com.glamnails.ai.domain.model.HistoryItem
import com.glamnails.ai.domain.model.Recommendation
import com.glamnails.ai.domain.model.RecommendationInput
import com.glamnails.ai.domain.repository.HistoryRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

class HistoryRepositoryImpl(private val dao: HistoryDao) : HistoryRepository {

    override fun observeHistory(): Flow<List<HistoryItem>> =
        dao.observeAll().map { list -> list.map(::toDomain) }

    override suspend fun getById(id: Long): HistoryItem? = dao.getById(id)?.let(::toDomain)

    override suspend fun save(input: RecommendationInput, result: Recommendation): Long =
        dao.insert(
            HistoryEntity(
                createdAt = System.currentTimeMillis(),
                inputSummary = input.description.take(60),
                resultSummary = "${result.styleTitle} · ${result.price.priceUah} грн",
                status = HistoryEntity.STATUS_DONE,
                description = input.description,
                length = input.length.code,
                occasion = input.occasion.code,
                removalNeeded = input.removalNeeded,
                style = result.style,
                styleTitle = result.styleTitle,
                confidence = result.confidence,
                priceUah = result.price.priceUah,
                durationMinutes = result.price.durationMinutes,
                explanation = result.explanation,
                advice = result.advice.joinToString(" • "),
                modelVersion = result.modelVersion
            )
        )

    override suspend fun delete(id: Long) = dao.deleteById(id)

    override suspend fun clear() = dao.clear()

    private fun toDomain(e: HistoryEntity) = HistoryItem(
        id = e.id,
        createdAt = e.createdAt,
        inputSummary = e.inputSummary,
        resultSummary = e.resultSummary,
        status = e.status,
        description = e.description,
        length = e.length,
        occasion = e.occasion,
        removalNeeded = e.removalNeeded,
        style = e.style,
        styleTitle = e.styleTitle,
        confidence = e.confidence,
        priceUah = e.priceUah,
        durationMinutes = e.durationMinutes,
        explanation = e.explanation,
        advice = e.advice,
        modelVersion = e.modelVersion
    )
}
