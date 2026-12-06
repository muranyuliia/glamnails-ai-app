package com.glamnails.ai.presentation.navigation

import androidx.compose.runtime.Composable
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.glamnails.ai.presentation.detail.DetailScreen
import com.glamnails.ai.presentation.history.HistoryScreen
import com.glamnails.ai.presentation.recommend.RecommendScreen

object Routes {
    const val RECOMMEND = "recommend"
    const val HISTORY = "history"
    const val DETAIL = "detail/{itemId}"
    fun detail(id: Long) = "detail/$id"
}

@Composable
fun AppNavigation() {
    val navController = rememberNavController()

    NavHost(navController = navController, startDestination = Routes.RECOMMEND) {
        composable(Routes.RECOMMEND) {
            RecommendScreen(onOpenHistory = { navController.navigate(Routes.HISTORY) })
        }
        composable(Routes.HISTORY) {
            HistoryScreen(
                onBack = { navController.popBackStack() },
                onOpenDetail = { id -> navController.navigate(Routes.detail(id)) }
            )
        }
        composable(
            route = Routes.DETAIL,
            arguments = listOf(navArgument("itemId") { type = NavType.LongType })
        ) { entry ->
            DetailScreen(
                itemId = entry.arguments?.getLong("itemId") ?: 0L,
                onBack = { navController.popBackStack() }
            )
        }
    }
}
