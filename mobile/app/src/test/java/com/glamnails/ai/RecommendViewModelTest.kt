package com.glamnails.ai

import com.glamnails.ai.data.repository.FakeRecommendationRepository
import com.glamnails.ai.data.repository.InMemoryHistoryRepository
import com.glamnails.ai.domain.model.AppError
import com.glamnails.ai.domain.usecase.GetRecommendationUseCase
import com.glamnails.ai.presentation.recommend.RecommendViewModel
import com.glamnails.ai.presentation.recommend.ResultState
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class RecommendViewModelTest {

    private val dispatcher = StandardTestDispatcher()

    @Before
    fun setUp() = Dispatchers.setMain(dispatcher)

    @After
    fun tearDown() = Dispatchers.resetMain()

    private fun viewModel(repo: FakeRecommendationRepository = FakeRecommendationRepository()) =
        RecommendViewModel(GetRecommendationUseCase(repo, InMemoryHistoryRepository()))

    @Test
    fun `initial state is idle`() {
        assertTrue(viewModel().state.value.result is ResultState.Idle)
    }

    @Test
    fun `successful submit moves state to success`() = runTest {
        val vm = viewModel()
        vm.onDescriptionChange("ніжний френч")

        vm.submit()
        advanceUntilIdle()

        assertTrue(vm.state.value.result is ResultState.Success)
    }

    @Test
    fun `double click does not duplicate request`() = runTest {
        val repo = FakeRecommendationRepository(delayMs = 100)
        val vm = viewModel(repo)
        vm.onDescriptionChange("ніжний френч")

        vm.submit()
        vm.submit()
        advanceUntilIdle()

        assertEquals(1, repo.callCount)
    }

    @Test
    fun `network error shows retry and keeps input`() = runTest {
        val vm = viewModel(FakeRecommendationRepository(error = AppError.Network))
        vm.onDescriptionChange("ніжний френч")

        vm.submit()
        advanceUntilIdle()

        assertTrue(vm.state.value.canRetry)
        assertEquals("ніжний френч", vm.state.value.description)
    }

    @Test
    fun `retry after error succeeds without restart`() = runTest {
        val repo = FakeRecommendationRepository()
        val vm = viewModel(repo)
        vm.onDescriptionChange("ніжний френч")

        vm.submit()
        advanceUntilIdle()
        vm.retry()
        advanceUntilIdle()

        assertEquals(2, repo.callCount)
        assertTrue(vm.state.value.result is ResultState.Success)
    }

    @Test
    fun `start new clears result and input`() = runTest {
        val vm = viewModel()
        vm.onDescriptionChange("ніжний френч")
        vm.submit()
        advanceUntilIdle()

        vm.startNew()

        assertTrue(vm.state.value.result is ResultState.Idle)
        assertEquals("", vm.state.value.description)
    }

    @Test
    fun `validation error is shown under the field`() = runTest {
        val vm = viewModel()
        vm.onDescriptionChange("ок")

        vm.submit()
        advanceUntilIdle()

        assertTrue(vm.state.value.descriptionError != null)
    }
}
