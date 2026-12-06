package com.glamnails.ai.domain.usecase

import com.glamnails.ai.domain.model.AppError
import com.glamnails.ai.domain.model.DataResult
import com.glamnails.ai.domain.model.Recommendation
import com.glamnails.ai.domain.model.RecommendationInput
import com.glamnails.ai.domain.repository.HistoryRepository
import com.glamnails.ai.domain.repository.RecommendationRepository

/**
 * Прикладний сценарій: перевірка введення -> запит до backend ->
 * збереження успішного результату в локальну історію (ЛР4, п.4).
 * Помилки та невалідні відповіді в історію не потрапляють.
 */
class GetRecommendationUseCase(
    private val recommendationRepository: RecommendationRepository,
    private val historyRepository: HistoryRepository
) {
    companion object {
        const val MIN_DESCRIPTION_LENGTH = 3
        const val MAX_DESCRIPTION_LENGTH = 500
    }

    suspend operator fun invoke(input: RecommendationInput): DataResult<Recommendation> {
        val description = input.description.trim()

        if (description.length < MIN_DESCRIPTION_LENGTH) {
            return DataResult.Failure(
                AppError.Validation("description", "Опишіть побажання: щонайменше 3 символи")
            )
        }
        if (description.length > MAX_DESCRIPTION_LENGTH) {
            return DataResult.Failure(
                AppError.Validation("description", "Опис задовгий: максимум 500 символів")
            )
        }
        if (description.none { it.isLetter() }) {
            return DataResult.Failure(
                AppError.Validation("description", "Опис має містити текст, а не лише цифри")
            )
        }

        val clean = input.copy(description = description)
        return when (val result = recommendationRepository.recommend(clean)) {
            is DataResult.Success -> {
                historyRepository.save(clean, result.data)
                result
            }
            is DataResult.Failure -> result
        }
    }
}

class ObserveHistoryUseCase(private val repository: HistoryRepository) {
    operator fun invoke() = repository.observeHistory()
}

class DeleteHistoryItemUseCase(private val repository: HistoryRepository) {
    suspend operator fun invoke(id: Long) = repository.delete(id)
}

class ClearHistoryUseCase(private val repository: HistoryRepository) {
    suspend operator fun invoke() = repository.clear()
}

class GetHistoryItemUseCase(private val repository: HistoryRepository) {
    suspend operator fun invoke(id: Long) = repository.getById(id)
}
