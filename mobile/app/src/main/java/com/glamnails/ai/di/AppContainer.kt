package com.glamnails.ai.di

import android.content.Context
import com.glamnails.ai.data.local.GlamNailsDatabase
import com.glamnails.ai.data.remote.NetworkModule
import com.glamnails.ai.data.repository.FakeRecommendationRepository
import com.glamnails.ai.data.repository.HistoryRepositoryImpl
import com.glamnails.ai.data.repository.RecommendationRepositoryImpl
import com.glamnails.ai.domain.repository.HistoryRepository
import com.glamnails.ai.domain.repository.RecommendationRepository
import com.glamnails.ai.domain.usecase.ClearHistoryUseCase
import com.glamnails.ai.domain.usecase.DeleteHistoryItemUseCase
import com.glamnails.ai.domain.usecase.GetHistoryItemUseCase
import com.glamnails.ai.domain.usecase.GetRecommendationUseCase
import com.glamnails.ai.domain.usecase.ObserveHistoryUseCase

/**
 * Composition root мобільного клієнта (ЛР5, варіант А, вимога 5).
 * Залежності створюються тут і передаються у ViewModel через конструктор.
 */
class AppContainer(context: Context) {

    private val db = GlamNailsDatabase.get(context)
    private val api = NetworkModule.createApiService()

    private val realRepository: RecommendationRepository = RecommendationRepositoryImpl(api)
    private val fakeRepository: RecommendationRepository = FakeRecommendationRepository()

    /** Debug-перемикання між real і fake repository (ЛР5, контрольне розширення). */
    var useFakeRepository: Boolean = false

    val recommendationRepository: RecommendationRepository
        get() = if (useFakeRepository) fakeRepository else realRepository

    val historyRepository: HistoryRepository = HistoryRepositoryImpl(db.historyDao())

    fun getRecommendationUseCase() =
        GetRecommendationUseCase(recommendationRepository, historyRepository)

    val observeHistoryUseCase = ObserveHistoryUseCase(historyRepository)
    val deleteHistoryItemUseCase = DeleteHistoryItemUseCase(historyRepository)
    val clearHistoryUseCase = ClearHistoryUseCase(historyRepository)
    val getHistoryItemUseCase = GetHistoryItemUseCase(historyRepository)
}
