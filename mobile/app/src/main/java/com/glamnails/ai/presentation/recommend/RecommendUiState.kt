package com.glamnails.ai.presentation.recommend

import com.glamnails.ai.domain.model.AppError
import com.glamnails.ai.domain.model.NailLength
import com.glamnails.ai.domain.model.Occasion
import com.glamnails.ai.domain.model.Recommendation

/** Явні стани екрана (ЛР5, варіант А, вимога 1). */
sealed interface ResultState {
    data object Idle : ResultState
    data object Loading : ResultState
    data class Success(val recommendation: Recommendation) : ResultState
    data class Error(val error: AppError) : ResultState
}

data class RecommendUiState(
    val description: String = "",
    val length: NailLength = NailLength.MEDIUM,
    val occasion: Occasion = Occasion.EVERYDAY,
    val removalNeeded: Boolean = false,
    val descriptionError: String? = null,
    val result: ResultState = ResultState.Idle
) {
    val isLoading: Boolean get() = result is ResultState.Loading
    /** Введені дані зберігаються, тому повтор можливий без перезапуску. */
    val canRetry: Boolean get() = result is ResultState.Error
}
