package com.glamnails.ai.domain.model

/**
 * Категорії помилок, зрозумілі мобільному інтерфейсу (ЛР5, варіант А, вимога 6).
 * Технічні повідомлення й stack trace користувачу не показуються.
 */
sealed class AppError(val userMessage: String) {

    data class Validation(val field: String?, val text: String) : AppError(text)

    data object Network : AppError(
        "Немає звʼязку із сервером. Перевірте мережу та спробуйте ще раз."
    )

    data object Timeout : AppError(
        "Сервер не відповів вчасно. Спробуйте ще раз."
    )

    data object AiUnavailable : AppError(
        "AI-компонент тимчасово недоступний. Спробуйте пізніше."
    )

    data class NoUsableResult(val advice: List<String>) : AppError(
        "Не вдалося визначити стиль за цим описом."
    )

    data object Server : AppError(
        "Сервіс повернув помилку. Спробуйте ще раз."
    )

    data object Unknown : AppError(
        "Сталася непередбачена помилка. Спробуйте ще раз."
    )
}

/** Результат операції без використання винятків у прикладному шарі. */
sealed interface DataResult<out T> {
    data class Success<T>(val data: T) : DataResult<T>
    data class Failure(val error: AppError) : DataResult<Nothing>
}
