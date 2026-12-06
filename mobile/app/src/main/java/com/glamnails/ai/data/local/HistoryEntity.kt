package com.glamnails.ai.data.local

import androidx.room.Entity
import androidx.room.PrimaryKey

/** Структура локального запису (ЛР4). Секрети й технічні логи не зберігаються. */
@Entity(tableName = "history")
data class HistoryEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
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
) {
    companion object {
        const val STATUS_DONE = "готово"
    }
}
