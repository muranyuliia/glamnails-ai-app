package com.glamnails.ai.presentation.history

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.glamnails.ai.domain.model.HistoryItem
import com.glamnails.ai.domain.usecase.ClearHistoryUseCase
import com.glamnails.ai.domain.usecase.DeleteHistoryItemUseCase
import com.glamnails.ai.domain.usecase.ObserveHistoryUseCase
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class HistoryUiState(
    val isLoading: Boolean = true,
    val items: List<HistoryItem> = emptyList()
) {
    val isEmpty: Boolean get() = !isLoading && items.isEmpty()
}

class HistoryViewModel(
    observeHistory: ObserveHistoryUseCase,
    private val deleteItem: DeleteHistoryItemUseCase,
    private val clearHistory: ClearHistoryUseCase
) : ViewModel() {

    private val _state = MutableStateFlow(HistoryUiState())
    val state: StateFlow<HistoryUiState> = _state.asStateFlow()

    init {
        viewModelScope.launch {
            observeHistory().collect { items ->
                _state.update { it.copy(isLoading = false, items = items) }
            }
        }
    }

    fun delete(id: Long) = viewModelScope.launch { deleteItem(id) }

    fun clear() = viewModelScope.launch { clearHistory() }
}
