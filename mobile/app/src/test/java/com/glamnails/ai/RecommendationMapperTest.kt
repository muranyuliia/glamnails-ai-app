package com.glamnails.ai

import com.glamnails.ai.data.mapper.RecommendationMapper
import com.glamnails.ai.data.remote.dto.ErrorResponseDto
import com.glamnails.ai.data.remote.dto.PriceDto
import com.glamnails.ai.data.remote.dto.RecommendResponseDto
import com.glamnails.ai.domain.model.AppError
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class RecommendationMapperTest {

    @Test
    fun `valid dto is mapped to domain`() {
        val dto = RecommendResponseDto(
            style = "french",
            styleTitle = "Френч",
            confidence = 0.9,
            price = PriceDto(650, 90, mapOf("base" to 450)),
            explanation = "пояснення",
            advice = listOf("порада"),
            modelVersion = "v2",
            processingMs = 12,
            requestId = "abc"
        )
        val domain = RecommendationMapper.toDomain(dto)
        assertEquals("french", domain?.style)
        assertEquals(650, domain?.price?.priceUah)
    }

    @Test
    fun `incomplete json returns null instead of crashing`() {
        val dto = RecommendResponseDto(null, null, null, null, null, null, null, null, null)
        assertNull(RecommendationMapper.toDomain(dto))
    }

    @Test
    fun `no usable result code is mapped to its own error category`() {
        val error = RecommendationMapper.toAppError(
            422, ErrorResponseDto("no_usable_result", "немає", null, listOf("порада"), null)
        )
        assertTrue(error is AppError.NoUsableResult)
    }

    @Test
    fun `http 503 is mapped to ai unavailable`() {
        val error = RecommendationMapper.toAppError(503, null)
        assertTrue(error is AppError.AiUnavailable)
    }
}
