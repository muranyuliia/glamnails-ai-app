package com.glamnails.ai.presentation.recommend

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.History
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.glamnails.ai.di.AppViewModelFactories
import com.glamnails.ai.domain.model.AppError
import com.glamnails.ai.domain.model.NailLength
import com.glamnails.ai.domain.model.Occasion
import com.glamnails.ai.domain.model.Recommendation
import com.glamnails.ai.presentation.common.ErrorBlock
import com.glamnails.ai.presentation.common.LoadingBlock

@OptIn(ExperimentalMaterial3Api::class, ExperimentalLayoutApi::class)
@Composable
fun RecommendScreen(
    onOpenHistory: () -> Unit,
    viewModel: RecommendViewModel = viewModel(factory = AppViewModelFactories.Recommend)
) {
    val state by viewModel.state.collectAsStateWithLifecycle()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("GlamNails AI") },
                actions = {
                    IconButton(onClick = onOpenHistory) {
                        Icon(Icons.Default.History, contentDescription = "Історія")
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            OutlinedTextField(
                value = state.description,
                onValueChange = viewModel::onDescriptionChange,
                label = { Text("Опишіть бажаний манікюр") },
                placeholder = { Text("ніжний бежевий френч на весілля") },
                isError = state.descriptionError != null,
                supportingText = { state.descriptionError?.let { Text(it) } },
                enabled = !state.isLoading,
                modifier = Modifier.fillMaxWidth()
            )

            Text("Довжина нігтів", style = MaterialTheme.typography.labelLarge)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                NailLength.entries.forEach { item ->
                    FilterChip(
                        selected = state.length == item,
                        onClick = { viewModel.onLengthChange(item) },
                        enabled = !state.isLoading,
                        label = { Text(item.titleUa) }
                    )
                }
            }

            Text("Привід", style = MaterialTheme.typography.labelLarge)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Occasion.entries.forEach { item ->
                    FilterChip(
                        selected = state.occasion == item,
                        onClick = { viewModel.onOccasionChange(item) },
                        enabled = !state.isLoading,
                        label = { Text(item.titleUa) }
                    )
                }
            }

            Row(verticalAlignment = Alignment.CenterVertically) {
                Switch(
                    checked = state.removalNeeded,
                    onCheckedChange = viewModel::onRemovalChange,
                    enabled = !state.isLoading
                )
                Text("Потрібне зняття покриття", modifier = Modifier.padding(start = 8.dp))
            }

            Button(
                onClick = viewModel::submit,
                enabled = !state.isLoading,
                modifier = Modifier.fillMaxWidth()
            ) { Text("Підібрати стиль") }

            when (val result = state.result) {
                is ResultState.Idle -> Text(
                    "Опишіть побажання та натисніть «Підібрати стиль».",
                    style = MaterialTheme.typography.bodySmall
                )

                is ResultState.Loading -> {
                    LoadingBlock()
                    OutlinedButton(
                        onClick = viewModel::cancel,
                        modifier = Modifier.fillMaxWidth()
                    ) { Text("Скасувати запит") }
                }

                is ResultState.Error -> ErrorBlock(
                    message = result.error.userMessage,
                    advice = (result.error as? AppError.NoUsableResult)?.advice.orEmpty(),
                    onAction = viewModel::retry
                )

                is ResultState.Success -> ResultCard(
                    recommendation = result.recommendation,
                    onNew = viewModel::startNew
                )
            }
        }
    }
}

@Composable
private fun ResultCard(recommendation: Recommendation, onNew: () -> Unit) {
    Card(modifier = Modifier.fillMaxWidth()) {
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            Text(recommendation.styleTitle, style = MaterialTheme.typography.titleLarge)
            Text("Орієнтовна вартість: ${recommendation.price.priceUah} грн")
            Text("Орієнтовний час: ${recommendation.price.durationMinutes} хв")
            Text(
                "Впевненість моделі: ${(recommendation.confidence * 100).toInt()}% " +
                    "(${recommendation.modelVersion})",
                style = MaterialTheme.typography.bodySmall
            )
            if (recommendation.explanation.isNotBlank()) {
                Text(recommendation.explanation, style = MaterialTheme.typography.bodyMedium)
            }
            recommendation.advice.forEach {
                Text("• $it", style = MaterialTheme.typography.bodySmall)
            }
            OutlinedButton(onClick = onNew, modifier = Modifier.fillMaxWidth()) {
                Text("Новий підбір")
            }
        }
    }
}
