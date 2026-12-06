package com.glamnails.ai.data.mapper

import com.glamnails.ai.data.remote.dto.ErrorResponseDto
import com.glamnails.ai.data.remote.dto.RecommendRequestDto
import com.glamnails.ai.data.remote.dto.RecommendResponseDto
import com.glamnails.ai.domain.model.AppError
import com.glamnails.ai.domain.model.PriceEstimate
import com.glamnails.ai.domain.model.Recommendation
import com.glamnails.ai.domain.model.RecommendationInput

/** Перетворення API <-> domain (ЛР5, варіант А, вимога 2). */
object RecommendationMapper {

    fun toRequest(input: RecommendationInput) = RecommendRequestDto(
        description = input.description,
        length = input.length.code,
        removalNeeded = input.removalNeeded,
        occasion = input.occasion.code
    )

    /** Повертає null, якщо відповідь неповна — клієнт не падає на некоректному JSON. */
    fun toDomain(dto: RecommendResponseDto?): Recommendation? {
        val style = dto?.style ?: return null
        val price = dto.price ?: return null
        val priceUah = price.priceUah ?: return null
        val duration = price.durationMinutes ?: return null
        return Recommendation(
            style = style,
            styleTitle = dto.styleTitle ?: style,
            confidence = dto.confidence ?: 0.0,
            price = PriceEstimate(priceUah, duration, price.breakdown.orEmpty()),
            explanation = dto.explanation.orEmpty(),
            advice = dto.advice.orEmpty(),
            modelVersion = dto.modelVersion.orEmpty(),
            processingMs = dto.processingMs ?: 0,
            requestId = dto.requestId.orEmpty()
        )
    }

    /** Технічна помилка -> визначена категорія для UI. */
    fun toAppError(httpCode: Int, body: ErrorResponseDto?): AppError = when (body?.code) {
        "validation_error" -> AppError.Validation(
            body.field,
            body.message ?: "Некоректні дані запиту"
        )
        "no_usable_result" -> AppError.NoUsableResult(body.advice.orEmpty())
        "ai_timeout" -> AppError.Timeout
        "ai_provider_error" -> AppError.AiUnavailable
        else -> when (httpCode) {
            in 400..499 -> AppError.Validation(null, body?.message ?: "Некоректний запит")
            504 -> AppError.Timeout
            503 -> AppError.AiUnavailable
            else -> AppError.Server
        }
    }
}
