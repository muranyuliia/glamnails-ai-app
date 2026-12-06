# Результати контрольного набору AI-компонента

Модель: TF-IDF(char_wb 3-5) + MultinomialNB(alpha=0.2), scikit-learn. Поріг впевненості v2: 0.45.

| ID | Тип | Вхід | Очікувано | v1 | v2 | conf v2 | час, мс | v1 | v2 |
|---|---|---|---|---|---|---|---|---|---|
| T1 | typical | ніжний бежевий френч на весілля | french | french | french | 1.00 | 7 | + | + |
| T2 | typical | градієнт від темного до світлого | gradient | gradient | gradient | 1.00 | 2 | + | + |
| T3 | typical | мінімалізм, тонкі лінії, нічого зайвого | minimal | minimal | minimal | 1.00 | 1 | + | + |
| T4 | typical | яскравий арт з квітами намальованими вручну | bright_art | bright_art | bright_art | 1.00 | 2 | + | + |
| T5 | typical | класичний червоний лак без дизайну | classic | classic | classic | 1.00 | 2 | + | + |
| T6 | typical | матовий бордо без блиску | matte | classic | matte | 1.00 | 1 | - | + |
| T7 | typical | новорічні блискітки на двох пальцях | glitter | minimal | glitter | 1.00 | 1 | - | + |
| T8 | typical | спокійний тілесний тон, майже прозоре покриття | nude | classic | nude | 1.00 | 1 | - | + |
| E1 | edge | френч | french | french | french | 0.99 | 1 | + | + |
| E2 | edge | хочу щось гарне на свято, довіряю майстру | unknown | minimal | unknown | - | 1 | - | + |
| N1 | invalid |     | validation_error | validation_error | validation_error | - | 0 | + | + |
| N2 | invalid | 1234567890 !!! | validation_error | validation_error | validation_error | - | 0 | + | + |

- Правильність на валідних прикладах (некоректні входи не враховано): **v1 = 60%, v2 = 100%**
- Регресія базової функції ЛР2: 5/5 прикладів збережено

Результат характеризує лише перевірені приклади і не узагальнюється на всі можливі описи.