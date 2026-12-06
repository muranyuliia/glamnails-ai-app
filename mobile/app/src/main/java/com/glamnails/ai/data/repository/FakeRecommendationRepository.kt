package com.glamnails.ai.data.repository

import com.glamnails.ai.domain.model.AppError
import com.glamnails.ai.domain.model.DataResult
import com.glamnails.ai.domain.model.PriceEstimate
import com.glamnails.ai.domain.model.Recommendation
import com.glamnails.ai.domain.model.RecommendationInput
import com.glamnails.ai.domain.repository.RecommendationRepository
import kotlinx.coroutines.delay

/**
 * Друга взаємозамінна реалізація того самого інтерфейсу (ЛР5, варіант А, вимога 4).
 * Використовується в unit-тестах і в debug-перемиканні без запущеного backend.
 */
class FakeRecommendationRepository(
    private val error: AppError? = null,
    private val delayMs: Long = 0,
    private val style: String = "french"
) : RecommendationRepository {

    var callCount: Int = 0
        private set

    override suspend fun recommend(input: RecommendationInput): DataResult<Recommendation> {
        callCount++
        if (delayMs > 0) delay(delayMs)
        error?.let { return DataResult.Failure(it) }
        return DataResult.Success(
            Recommendation(
                style = style,
                styleTitle = "Френч",
                confidence = 0.93,
                price = PriceEstimate(
                    priceUah = 650,
                    durationMinutes = 90,
                    breakdown = mapOf("base" to 450, "style" to 120, "length" to 80, "removal" to 0)
                ),
                explanation = "Тестове пояснення",
                advice = listOf("Орієнтовні ціна і час"),
                modelVersion = "fake",
                processingMs = 5,
                requestId = "fake-request-id"
            )
        )
    }

    override suspend fun isBackendAvailable(): Boolean = error == null
}
