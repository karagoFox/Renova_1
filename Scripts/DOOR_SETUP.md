# Двери: подключение открытия по E (0,5 м)

BP_Door уже создан и расставлен (5 дверей). Компоненты настроены:
- **Hinge** — петля, вокруг неё поворачивается полотно
- **DoorPanel** — полотно (куб 300×300 см под каждую дверь масштабируется)
- **Box** — зона близости: полотно + 50 см со всех сторон

Собрать граф можно только в редакторе (Python API 5.7 не создаёт ноды). Это 8 нод, ~5 минут:

## Event Graph BP_Door (`/Game/MY_Content/Doors/BP_Door`)

1. **Component Begin Overlap (Box)**
   Выдели `Box` в панели Components → ПКМ в графе → «Add Component Begin Overlap».

2. **Enable Input**
   Exec: `BeginOverlap` → `Enable Input`.
   В пин `PlayerController` — ноду **Get Player Controller** (Index = 0).

3. **Component End Overlap (Box)** → **Disable Input**
   Тот же `Get Player Controller` в пин `PlayerController`.

4. **Input Key: E**
   ПКМ → «Input Key...» → клавиша **E**.

5. **FlipFlop**
   `Pressed` (E) → вход FlipFlop.

6. **Set Relative Rotation (Hinge)** — открытие
   Выход `A` FlipFlop → `Set Relative Rotation`, Target = **Hinge**,
   `New Rotation`: **Yaw = −100** (полотно поворачивается на петле).

7. **Set Relative Rotation (Hinge)** — закрытие
   Выход `B` FlipFlop → второй `Set Relative Rotation`, `New Rotation`: **Yaw = 0**.

8. **Compile → Save**.

Итоговая схема:

```
BeginOverlap(Box) → Enable Input (PlayerController 0)
EndOverlap(Box)   → Disable Input (PlayerController 0)
E (Pressed) → FlipFlop
   A → SetRelativeRotation(Hinge, Yaw=-100)   // открыть
   B → SetRelativeRotation(Hinge, Yaw=0)      // закрыть
```

Проверка: PIE → подойти к двери вплотную (до 0,5 м) → E открывает, повторное E закрывает.

Если захочешь плавное открытие вместо мгновенного — заменим на Timeline позже.
