package com.glamnails.ai.data.remote.dto

import com.google.gson.annotations.SerializedName

/** API-моделі. Відокремлені від domain-моделей (ЛР5, варіант А, вимога 2). */

data class RecommendRequestDto(
    @SerializedName("description") val description: String,
    @SerializedName("length") val length: String,
    @SerializedName("removal_needed") val removalNeeded: Boolean,
    @SerializedName("occasion") val occasion: String?
)

data class PriceDto(
    @SerializedName("price_uah") val priceUah: Int?,
    @SerializedName("duration_minutes") val durationMinutes: Int?,
    @SerializedName("breakdown") val breakdown: Map<String, Int>?
)

data class RecommendResponseDto(
    @SerializedName("style") val style: String?,
    @SerializedName("style_title") val styleTitle: String?,
    @SerializedName("confidence") val confidence: Double?,
    @SerializedName("price") val price: PriceDto?,
    @SerializedName("explanation") val explanation: String?,
    @SerializedName("advice") val advice: List<String>?,
    @SerializedName("model_version") val modelVersion: String?,
    @SerializedName("processing_ms") val processingMs: Int?,
    @SerializedName("request_id") val requestId: String?
)

data class ErrorResponseDto(
    @SerializedName("code") val code: String?,
    @SerializedName("message") val message: String?,
    @SerializedName("field") val field: String?,
    @SerializedName("advice") val advice: List<String>?,
    @SerializedName("request_id") val requestId: String?
)

data class HealthResponseDto(
    @SerializedName("status") val status: String?,
    @SerializedName("ai_ready") val aiReady: Boolean?
)
