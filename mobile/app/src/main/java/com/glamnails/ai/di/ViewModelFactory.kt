package com.glamnails.ai.di

import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.ViewModelProvider.AndroidViewModelFactory.Companion.APPLICATION_KEY
import androidx.lifecycle.viewmodel.CreationExtras
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.glamnails.ai.GlamNailsApplication
import com.glamnails.ai.presentation.detail.DetailViewModel
import com.glamnails.ai.presentation.history.HistoryViewModel
import com.glamnails.ai.presentation.recommend.RecommendViewModel

private fun CreationExtras.container(): AppContainer =
    (this[APPLICATION_KEY] as GlamNailsApplication).container

object AppViewModelFactories {

    val Recommend: ViewModelProvider.Factory = viewModelFactory {
        initializer { RecommendViewModel(container().getRecommendationUseCase()) }
    }

    val History: ViewModelProvider.Factory = viewModelFactory {
        initializer {
            val c = container()
            HistoryViewModel(
                observeHistory = c.observeHistoryUseCase,
                deleteItem = c.deleteHistoryItemUseCase,
                clearHistory = c.clearHistoryUseCase
            )
        }
    }

    fun detail(itemId: Long): ViewModelProvider.Factory = viewModelFactory {
        initializer { DetailViewModel(container().getHistoryItemUseCase, itemId) }
    }
}
