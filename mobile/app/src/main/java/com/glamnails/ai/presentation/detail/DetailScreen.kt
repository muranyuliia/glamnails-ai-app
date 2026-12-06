package com.glamnails.ai.presentation.detail

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.glamnails.ai.di.AppViewModelFactories
import com.glamnails.ai.domain.model.NailLength
import com.glamnails.ai.domain.model.Occasion
import com.glamnails.ai.presentation.common.EmptyBlock
import com.glamnails.ai.presentation.common.LoadingBlock

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DetailScreen(itemId: Long, onBack: () -> Unit) {
    val viewModel: DetailViewModel = viewModel(factory = AppViewModelFactories.detail(itemId))
    val state by viewModel.state.collectAsStateWithLifecycle()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Деталі результату") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Назад")
                    }
                }
            )
        }
    ) { padding ->
        val item = state.item
        when {
            state.isLoading -> LoadingBlock(modifier = Modifier.padding(padding))
            item == null -> EmptyBlock(
                "Запис не знайдено",
                "Можливо, його було видалено.",
                Modifier.padding(padding)
            )
            else -> Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(padding)
                    .verticalScroll(rememberScrollState())
                    .padding(16.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Text("Запит", style = MaterialTheme.typography.titleMedium)
                Text(item.description)
                Text("Довжина: ${NailLength.from(item.length).titleUa}")
                Text("Привід: ${Occasion.from(item.occasion).titleUa}")
                Text("Зняття покриття: ${if (item.removalNeeded) "так" else "ні"}")

                HorizontalDivider(modifier = Modifier.padding(vertical = 8.dp))

                Text("Результат", style = MaterialTheme.typography.titleMedium)
                Text(item.styleTitle, style = MaterialTheme.typography.titleLarge)
                Text("Вартість: ${item.priceUah} грн")
                Text("Тривалість: ${item.durationMinutes} хв")
                Text("Впевненість: ${(item.confidence * 100).toInt()}%")
                Text("Версія моделі: ${item.modelVersion}")
                if (item.explanation.isNotBlank()) Text(item.explanation)
                if (item.advice.isNotBlank()) {
                    Text(item.advice, style = MaterialTheme.typography.bodySmall)
                }
                Text(
                    "Це збережений історичний результат. Новий запуск AI його не змінює.",
                    style = MaterialTheme.typography.labelSmall
                )
            }
        }
    }
}
