package com.glamnails.ai.domain.model

/** Domain-моделі мобільного клієнта. Не залежать від JSON і Room. */

enum class NailLength(val code: String, val titleUa: String) {
    SHORT("short", "Коротка"),
    MEDIUM("medium", "Середня"),
    LONG("long", "Довга");

    companion object {
        fun from(code: String): NailLength = entries.firstOrNull { it.code == code } ?: MEDIUM
    }
}

enum class Occasion(val code: String, val titleUa: String) {
    EVERYDAY("everyday", "Щодня"),
    WORK("work", "Робота"),
    PARTY("party", "Свято"),
    WEDDING("wedding", "Весілля");

    companion object {
        fun from(code: String?): Occasion = entries.firstOrNull { it.code == code } ?: EVERYDAY
    }
}

data class RecommendationInput(
    val description: String,
    val length: NailLength,
    val removalNeeded: Boolean,
    val occasion: Occasion
)

data class PriceEstimate(
    val priceUah: Int,
    val durationMinutes: Int,
    val breakdown: Map<String, Int>
)

data class Recommendation(
    val style: String,
    val styleTitle: String,
    val confidence: Double,
    val price: PriceEstimate,
    val explanation: String,
    val advice: List<String>,
    val modelVersion: String,
    val processingMs: Int,
    val requestId: String
)

/** Запис локальної історії (ЛР4). */
data class HistoryItem(
    val id: Long,
    val createdAt: Long,
    val inputSummary: String,
    val resultSummary: String,
    val status: String,
    val description: String,
    val length: String,
    val occasion: String,
    val removalNeeded: Boolean,
    val style: String,
    val styleTitle: String,
    val confidence: Double,
    val priceUah: Int,
    val durationMinutes: Int,
    val explanation: String,
    val advice: String,
    val modelVersion: String
)
