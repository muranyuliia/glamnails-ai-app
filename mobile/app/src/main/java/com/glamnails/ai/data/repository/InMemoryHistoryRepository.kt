package com.glamnails.ai.data.repository

import com.glamnails.ai.domain.model.HistoryItem
import com.glamnails.ai.domain.model.Recommendation
import com.glamnails.ai.domain.model.RecommendationInput
import com.glamnails.ai.domain.repository.HistoryRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow

/** Реалізація історії в памʼяті: для unit-тестів без Room. */
class InMemoryHistoryRepository : HistoryRepository {

    private val state = MutableStateFlow<List<HistoryItem>>(emptyList())
    private var nextId = 1L

    override fun observeHistory(): Flow<List<HistoryItem>> = state.asStateFlow()

    override suspend fun getById(id: Long): HistoryItem? = state.value.firstOrNull { it.id == id }

    override suspend fun save(input: RecommendationInput, result: Recommendation): Long {
        val id = nextId++
        val item = HistoryItem(
            id = id,
            createdAt = System.currentTimeMillis(),
            inputSummary = input.description.take(60),
            resultSummary = "${result.styleTitle} · ${result.price.priceUah} грн",
            status = "готово",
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
        state.value = listOf(item) + state.value
        return id
    }

    override suspend fun delete(id: Long) {
        state.value = state.value.filterNot { it.id == id }
    }

    override suspend fun clear() {
        state.value = emptyList()
    }
}
