package com.glamnails.ai.presentation.recommend

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.glamnails.ai.domain.model.AppError
import com.glamnails.ai.domain.model.DataResult
import com.glamnails.ai.domain.model.NailLength
import com.glamnails.ai.domain.model.Occasion
import com.glamnails.ai.domain.model.RecommendationInput
import com.glamnails.ai.domain.usecase.GetRecommendationUseCase
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

/**
 * ViewModel не знає про HTTP, JSON і Room — лише про use case (ЛР5, варіант А).
 */
class RecommendViewModel(
    private val getRecommendation: GetRecommendationUseCase
) : ViewModel() {

    private val _state = MutableStateFlow(RecommendUiState())
    val state: StateFlow<RecommendUiState> = _state.asStateFlow()

    private var job: Job? = null

    fun onDescriptionChange(value: String) =
        _state.update { it.copy(description = value, descriptionError = null) }

    fun onLengthChange(value: NailLength) = _state.update { it.copy(length = value) }

    fun onOccasionChange(value: Occasion) = _state.update { it.copy(occasion = value) }

    fun onRemovalChange(value: Boolean) = _state.update { it.copy(removalNeeded = value) }

    /** Повторне натискання не створює дублюючих запитів (ЛР7, перевірка 5). */
    fun submit() {
        if (job?.isActive == true) return
        val current = _state.value
        _state.update { it.copy(result = ResultState.Loading, descriptionError = null) }

        job = viewModelScope.launch {
            val input = RecommendationInput(
                description = current.description,
                length = current.length,
                removalNeeded = current.removalNeeded,
                occasion = current.occasion
            )
            when (val result = getRecommendation(input)) {
                is DataResult.Success ->
                    _state.update { it.copy(result = ResultState.Success(result.data)) }

                is DataResult.Failure -> {
                    val error = result.error
                    _state.update {
                        it.copy(
                            result = ResultState.Error(error),
                            descriptionError = (error as? AppError.Validation)?.text
                        )
                    }
                }
            }
        }
    }

    /** Повтор без втрати введених даних (ЛР5, контрольне розширення). */
    fun retry() = submit()

    /** Скасування активного запиту. */
    fun cancel() {
        job?.cancel()
        job = null
        _state.update { it.copy(result = ResultState.Idle) }
    }

    /** Очищення результату і початок нового сценарію. */
    fun startNew() {
        job?.cancel()
        job = null
        _state.value = RecommendUiState()
    }
}
