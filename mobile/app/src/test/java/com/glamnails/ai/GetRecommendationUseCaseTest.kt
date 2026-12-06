package com.glamnails.ai

import com.glamnails.ai.data.repository.FakeRecommendationRepository
import com.glamnails.ai.data.repository.InMemoryHistoryRepository
import com.glamnails.ai.domain.model.AppError
import com.glamnails.ai.domain.model.DataResult
import com.glamnails.ai.domain.model.NailLength
import com.glamnails.ai.domain.model.Occasion
import com.glamnails.ai.domain.model.RecommendationInput
import com.glamnails.ai.domain.usecase.GetRecommendationUseCase
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** Прикладна логіка перевіряється без реального backend (ЛР5, варіант А). */
class GetRecommendationUseCaseTest {

    private fun input(text: String = "ніжний френч") = RecommendationInput(
        description = text,
        length = NailLength.MEDIUM,
        removalNeeded = false,
        occasion = Occasion.WEDDING
    )

    @Test
    fun `successful request is saved to history`() = runTest {
        val history = InMemoryHistoryRepository()
        val useCase = GetRecommendationUseCase(FakeRecommendationRepository(), history)

        val result = useCase(input())

        assertTrue(result is DataResult.Success)
        assertEquals(1, history.observeHistory().first().size)
    }

    @Test
    fun `short description is rejected before network call`() = runTest {
        val repo = FakeRecommendationRepository()
        val useCase = GetRecommendationUseCase(repo, InMemoryHistoryRepository())

        val result = useCase(input("ок"))

        assertTrue(result is DataResult.Failure)
        assertTrue((result as DataResult.Failure).error is AppError.Validation)
        assertEquals(0, repo.callCount)
    }

    @Test
    fun `description without letters is rejected`() = runTest {
        val useCase = GetRecommendationUseCase(
            FakeRecommendationRepository(), InMemoryHistoryRepository()
        )
        val result = useCase(input("12345"))
        assertTrue(result is DataResult.Failure)
    }

    @Test
    fun `network error is not saved to history`() = runTest {
        val history = InMemoryHistoryRepository()
        val useCase = GetRecommendationUseCase(
            FakeRecommendationRepository(error = AppError.Network), history
        )

        val result = useCase(input())

        assertTrue(result is DataResult.Failure)
        assertTrue(history.observeHistory().first().isEmpty())
    }

    @Test
    fun `no usable result keeps history empty and carries advice`() = runTest {
        val history = InMemoryHistoryRepository()
        val error = AppError.NoUsableResult(listOf("Вкажіть колір"))
        val useCase = GetRecommendationUseCase(
            FakeRecommendationRepository(error = error), history
        )

        val result = useCase(input())

        val failure = result as DataResult.Failure
        assertTrue((failure.error as AppError.NoUsableResult).advice.isNotEmpty())
        assertTrue(history.observeHistory().first().isEmpty())
    }
}
