package com.glamnails.ai.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val Rose = Color(0xFFB03A6E)
private val RoseLight = Color(0xFFFFD8E6)
private val Plum = Color(0xFF5B2A49)

private val LightColors = lightColorScheme(
    primary = Rose,
    onPrimary = Color.White,
    primaryContainer = RoseLight,
    onPrimaryContainer = Plum,
    secondary = Color(0xFF7D5260),
    background = Color(0xFFFFF8FA),
    surface = Color(0xFFFFFBFE)
)

private val DarkColors = darkColorScheme(
    primary = Color(0xFFFFB0CE),
    onPrimary = Color(0xFF5B1138),
    primaryContainer = Color(0xFF7B2950),
    onPrimaryContainer = RoseLight,
    secondary = Color(0xFFE0BDC9)
)

@Composable
fun GlamNailsTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    MaterialTheme(
        colorScheme = if (darkTheme) DarkColors else LightColors,
        typography = MaterialTheme.typography,
        content = content
    )
}
