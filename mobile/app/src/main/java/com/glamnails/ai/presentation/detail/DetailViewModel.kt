package com.glamnails.ai.presentation.detail

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.glamnails.ai.domain.model.HistoryItem
import com.glamnails.ai.domain.usecase.GetHistoryItemUseCase
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

data class DetailUiState(
    val isLoading: Boolean = true,
    val item: HistoryItem? = null
)

class DetailViewModel(
    private val getItem: GetHistoryItemUseCase,
    private val itemId: Long
) : ViewModel() {

    private val _state = MutableStateFlow(DetailUiState())
    val state: StateFlow<DetailUiState> = _state.asStateFlow()

    init {
        viewModelScope.launch {
            _state.value = DetailUiState(isLoading = false, item = getItem(itemId))
        }
    }
}
