def place_equipment():
    # ============ R1 лестничная шахта (23.8x13.9) ============
    # два марша с площадкой (высота -1 ~5 м), трубы вдоль западной стены
    stair_run("Room_01", 400, 240, -1, steps=10, label="Лестница_на_минус1")
    stair_run("Room_01", 520, 190, -1, steps=10, label="Лестница_на_минус1")
    stair_side_rail("Room_01", 378, 240, -1, steps=10, label="Лестница_ограждение")
    stair_side_rail("Room_01", 542, 190, -1, steps=10, label="Лестница_ограждение")
    pipe_run("Room_01", (352, 120), (352, 235), 140, 0.8)
    pipe_run("Room_01", (352, 120), (410, 120), 260, 0.6)
    vertical_pipe("Room_01", 410, 120, Z("Room_01") + 140, Z("Room_01") + 260, 0.6)
    wall_pipes("Room_01", z_list=(320,), diameter=0.4, sides="w")
    cable_tray("Room_01", "e", z=270, width=0.3)

    # ============ Lift_02: кабина + пост + шахтные трубы ============
    spawn(cube, WX(656), WY(170), Z("Lift_02") + 125, 200, 200, 250,
          "Details_M2/Lift_02", "П_Лифт_кабина")
    spawn(cube, WX(628), WY(170), Z("Lift_02") + 120, 20, 30, 50,
          "Details_M2/Lift_02", "П_Лифт_пост")
    vertical_pipe("Lift_02", 622, 100, Z("Lift_02") + 20, Z("Lift_02") + 360, 0.25)
    vertical_pipe("Lift_02", 622, 230, Z("Lift_02") + 20, Z("Lift_02") + 360, 0.2)

    # ============ R2 венткамера: 4 крупных вентилятора 2x2 у восточной стены ============
    for gx in (795, 845):
        for gy in (150, 208):
            spawn(cyl, WX(gx), WY(gy), Z("Room_02") + 40, 1.6, 1.6, 0.8,
                  "System_M2/Room_02", "П_Вентилятор")
            vertical_pipe("Room_02", gx, gy, Z("Room_02") + 80, Z("Room_02") + 420, 1.0)
    pipe_run("Room_02", (795, 150), (845, 150), 180, 0.5)
    pipe_run("Room_02", (795, 208), (845, 208), 180, 0.5)
    wall_pipes("Room_02", z_list=(300,), diameter=0.4, sides="w")
    spawn(cube, WX(716), WY(142), Z("Room_02") + 100, 50, 60, 200,
          "Details_M2/Room_02", "П_Шкаф")

    # ============ R3 кабельная галерея (63.8x7.7): лотки + шкафы + кабель-стояки ============
    cable_tray("Room_03", "n", z=270)
    cable_tray("Room_03", "s", z=270)
    # шкафы между дверными проёмами южной стены (двери x=460,580,760,915,1005)
    for cx_ in (500, 660, 840, 960):
        spawn(cube, WX(cx_), WY(330), Z("Room_03") + 100, 50, 50, 200,
              "Details_M2/Room_03", "П_Шкаф")
    # низкая трасса у северной стены сегментами между дверей (448,520,655,760,890)
    for (a, b) in ((350, 440), (458, 510), (530, 645), (670, 750), (770, 880), (900, 1055)):
        pipe_run("Room_03", (a, 262), (b, 262), 60, 0.3)
    # кабель-стояки от южного лотка к шкафам
    for cx_ in (520, 760, 915):
        vertical_pipe("Room_03", cx_, 333, Z("Room_03") + 60, Z("Room_03") + 270, 0.08)
    for cx_ in (430, 700):
        spawn(cyl, WX(cx_), WY(320), Z("Room_03") + 30, 0.5, 0.5, 0.5,
              "System_M2/Room_03", "П_Вентиль")
    for cx_ in (505, 665, 845):
        spawn(cube, WX(cx_), WY(300), Z("Room_03") + 25, 50, 50, 50,
              "Details_M2/Room_03", "П_Ящик")

    # ============ R4 распределительная подстанция (12.7x13.9) ============
    for gy in (120, 148, 176, 204, 232):
        spawn(cube, WX(992), WY(gy), Z("Room_04") + 105, 45, 24, 210,
              "Details_M2/Room_04", "П_Шкаф")
    for gy in (130, 170, 210):
        spawn(cube, WX(884), WY(gy), Z("Room_04") + 90, 60, 30, 180,
              "Details_M2/Room_04", "П_Панель")
    x0, y0, x1, y1 = rect("Room_04")
    spawn(cube, WX((x0 + x1) / 2), WY(y0 + 10), Z("Room_04") + 250,
          (x1 - x0 - 30) * PX, 25, 25, "System_M2/Room_04", "П_Шинопровод")
    spawn(sph, WX(905), WY(225), Z("Room_04") + 120, 0.5, 0.5, 0.5,
          "System_M2/Room_04", "П_Запорный_клапан")
    vertical_pipe("Room_04", 905, 225, Z("Room_04") + 120, Z("Room_04") + 300, 0.2)
    wall_pipes("Room_04", z_list=(310,), diameter=0.4, sides="s")
    cable_tray("Room_04", "s", z=270)

    # ============ R5 ремонтная мастерская (21.4x10.7) ============
    for cx_ in (340, 420, 500):
        spawn(cube, WX(cx_), WY(362), Z("Room_05") + 45, 170, 80, 90,
              "Details_M2/Room_05", "П_Верстак")
        spawn(cube, WX(cx_), WY(362), Z("Room_05") + 95, 160, 70, 10,
              "Details_M2/Room_05", "П_Верстак_настил")
    spawn(cube, WX(430), WY(415), Z("Room_05") + 45, 80, 180, 90,
          "Details_M2/Room_05", "П_Верстак", rot=(0, 90, 0))
    spawn(cube, WX(320), WY(420), Z("Room_05") + 100, 40, 60, 200,
          "Details_M2/Room_05", "П_Шкаф")
    spawn(cube, WX(512), WY(418), Z("Room_05") + 100, 40, 60, 200,
          "Details_M2/Room_05", "П_Шкаф")
    for i in range(5):
        spawn(cube, WX(340 + 40 * i), WY(445), Z("Room_05") + 25, 50, 50, 50,
              "Details_M2/Room_05", "П_Ящик")
    for cx_ in (360, 440):
        spawn(cube, WX(cx_), WY(452), Z("Room_05") + 75, 60, 40, 150,
              "Details_M2/Room_05", "П_Стеллаж")
    wall_pipes("Room_05", z_list=(300,), diameter=0.4, sides="w")

    # ============ R6 склад запчастей (20.8x16.5) ============
    for ry in (485, 545):
        for i in range(4):
            spawn(cube, WX(335 + 55 * i), WY(ry), Z("Room_06") + 75, 60, 180, 150,
                  "Details_M2/Room_06", "П_Стеллаж")
    # центральный остров паллет с ящиками
    for py in (590, 625):
        for i in range(4):
            spawn(cube, WX(360 + 45 * i), WY(py), Z("Room_06") + 25, 50, 50, 50,
                  "Details_M2/Room_06", "П_Ящик")
    for bx, by in [(520, 600), (520, 640), (340, 632), (395, 640)]:
        spawn(cyl, WX(bx), WY(by), Z("Room_06") + 45, 0.8, 0.8, 0.9,
              "Details_M2/Room_06", "П_Бочка")
    spawn(cube, WX(530), WY(500), Z("Room_06") + 100, 40, 60, 200,
          "Details_M2/Room_06", "П_Шкаф")
    pipe_run("Room_06", (318, 470), (318, 640), 150, 0.5)
    wall_pipes("Room_06", z_list=(220, 290), diameter=0.4, sides="w")
    cable_tray("Room_06", "w", z=250, width=0.3)

    # ============ R7 компрессорная станция (23.3x21.4) ============
    # западный ряд крупных агрегатов
    machine_group("Room_07", 0.14, 0.22)
    machine_group("Room_07", 0.14, 0.50)
    machine_group("Room_07", 0.14, 0.78)
    # центральные ряды
    machine_group("Room_07", 0.44, 0.28)
    machine_group("Room_07", 0.44, 0.52)
    pump_group("Room_07", 0.62, 0.34)
    pump_group("Room_07", 0.62, 0.58)
    # восточная трубная стойка + коллектор
    for gy in (390, 455, 520):
        vertical_pipe("Room_07", 862, gy, Z("Room_07") + 40, Z("Room_07") + 360, 0.6)
    pipe_run("Room_07", (862, 380), (862, 540), 80, 0.8)
    # ресивер горизонтальный вдоль северной стены
    spawn(cyl, WX(760), WY(360), Z("Room_07") + 100, 1.2, 1.2, 3.6,
          "System_M2/Room_07", "П_Ресивер", rot=(90, 0, 0))
    # верхние ярусы
    wall_pipes("Room_07", z_list=(260,), diameter=0.8, sides="n")
    wall_pipes("Room_07", z_list=(320,), diameter=0.6, sides="ne")
    for fx, fy in [(0.30, 0.36), (0.55, 0.72), (0.78, 0.40)]:
        vx, vy = frac("Room_07", fx, fy)
        spawn(cyl, vx, vy, Z("Room_07") + 40, 0.5, 0.5, 0.5,
              "System_M2/Room_07", "П_Вентиль")

    # ============ R8 коридор технических труб (6.2x21.4): ярусы обеих стен ============
    for z, d in ((240, 1.0), (300, 0.8), (360, 0.5)):
        wall_pipes("Room_08", z_list=(z,), diameter=d, sides="w")
        wall_pipes("Room_08", z_list=(z,), diameter=d, sides="e")
    # нижний ярус сегментами (двери y=341,430,460,584)
    for (a, b) in ((350, 415), (476, 575)):
        pipe_run("Room_08", (556, a), (556, b), 120, 0.8)
        pipe_run("Room_08", (610, a), (610, b), 120, 0.6)
    for gy in (385, 465, 545):
        vertical_pipe("Room_08", 556, gy, Z("Room_08") + 120, Z("Room_08") + 300, 0.3)
        vertical_pipe("Room_08", 610, gy, Z("Room_08") + 120, Z("Room_08") + 300, 0.3)
        spawn(cyl, WX(583), WY(gy), Z("Room_08") + 150, 0.5, 0.5, 0.5,
              "System_M2/Room_08", "П_Вентиль")
    cable_tray("Room_08", "w", z=200, width=0.3)

    # ============ Corr_08E (5.9x21.4): ярусы обеих стен ============
    for z, d in ((240, 0.8), (300, 0.6), (360, 0.4)):
        wall_pipes("Corr_08E", z_list=(z,), diameter=d, sides="w")
        wall_pipes("Corr_08E", z_list=(z,), diameter=d, sides="e")
    for (a, b) in ((350, 440), (480, 575)):
        pipe_run("Corr_08E", (891, a), (891, b), 120, 0.6)
        pipe_run("Corr_08E", (942, a), (942, b), 120, 0.5)
    for gy in (395, 505):
        vertical_pipe("Corr_08E", 891, gy, Z("Corr_08E") + 120, Z("Corr_08E") + 300, 0.25)
        vertical_pipe("Corr_08E", 942, gy, Z("Corr_08E") + 120, Z("Corr_08E") + 300, 0.25)
    for gy in (430, 520):
        spawn(cyl, WX(916), WY(gy), Z("Corr_08E") + 180, 0.5, 0.5, 0.5,
              "System_M2/Corr_08E", "П_Вентиль")

    # ============ R8B главный коллекторный коридор (35.4x6.3) ============
    wall_pipes("Room_08B", z_list=(200,), diameter=1.2, sides="n", offset=16)
    wall_pipes("Room_08B", z_list=(280,), diameter=1.0, sides="n", offset=16)
    # низкий ярус сегментами (двери севера x=583,750,910)
    for (a, b) in ((560, 730), (770, 890), (930, 945)):
        pipe_run("Room_08B", (a, 600), (b, 600), 120, 0.8)
    # южный низкий коллектор сегментами (двери юга x=675,880)
    for (a, b) in ((560, 660), (690, 865), (895, 940)):
        pipe_run("Room_08B", (a, 648), (b, 648), 40, 0.5)
    for gx in (640, 780, 900):
        spawn(cyl, WX(gx), WY(648), Z("Room_08B") + 50, 0.5, 0.5, 0.5,
              "System_M2/Room_08B", "П_Вентиль")
        vertical_pipe("Room_08B", gx, 648, Z("Room_08B") + 40, Z("Room_08B") + 200, 0.25)
        vertical_pipe("Room_08B", gx, 600, Z("Room_08B") + 120, Z("Room_08B") + 280, 0.25)
    cable_tray("Room_08B", "s", z=260, width=0.35)

    # ============ R9 вентиляционный узел (10.1x19.7) ============
    spawn(cube, WX(990), WY(425), Z("Room_09") + 20, 150, 150, 40,
          "System_M2/Room_09", "П_Вентилятор_основание")
    spawn(cyl, WX(990), WY(425), Z("Room_09") + 110, 1.6, 1.6, 1.2,
          "System_M2/Room_09", "П_Вентилятор_барабан", rot=(90, 0, 0))
    for gy in (390, 465):
        vertical_pipe("Room_09", 1005, gy, Z("Room_09") + 80, Z("Room_09") + 420, 1.0)
    pipe_run("Room_09", (1005, 390), (1005, 465), 140, 0.5)
    # восточная трубная стойка
    for gy in (380, 440, 500):
        vertical_pipe("Room_09", 1052, gy, Z("Room_09") + 40, Z("Room_09") + 340, 0.5)
    pipe_run("Room_09", (1052, 370), (1052, 520), 100, 0.6)
    spawn(cube, WX(962), WY(390), Z("Room_09") + 100, 50, 60, 200,
          "Details_M2/Room_09", "П_Шкаф")
    spawn(cube, WX(962), WY(486), Z("Room_09") + 100, 50, 60, 200,
          "Details_M2/Room_09", "П_Шкаф")
    wall_pipes("Room_09", z_list=(240,), diameter=0.4, sides="w")

    # ============ R13 грузовая шахта: рама + платформа + высокие трубы ============
    x0, y0, x1, y1 = rect("Room_13")
    for cx_ in (x0 + 12, x1 - 12):
        for cy_ in (y0 + 12, y1 - 12):
            spawn(cube, WX(cx_), WY(cy_), Z("Room_13") + 150, 20, 20, 300,
                  "System_M2/Room_13", "П_Шахта_стойка")
    spawn(cube, WX((x0 + x1) / 2), WY((y0 + y1) / 2), Z("Room_13") + 10,
          (x1 - x0 - 24) * PX, (y1 - y0 - 24) * PX, 20, "System_M2/Room_13", "П_Шахта_платформа")
    wall_pipes("Room_13", z_list=(280,), diameter=0.3, sides="w")

    # ============ R14 тоннель к жилому корпусу (11.9x8.1) ============
    wall_pipes("Room_14", z_list=(160,), diameter=0.8, sides="n")
    wall_pipes("Room_14", z_list=(240,), diameter=0.6, sides="s")
    cable_tray("Room_14", "n", z=300, width=0.3)
    spawn(cyl, WX(1090), WY(625), Z("Room_14") + 150, 0.5, 0.5, 0.5,
          "System_M2/Room_14", "П_Вентиль")
    vertical_pipe("Room_14", 1090, 625, Z("Room_14") + 150, Z("Room_14") + 300, 0.2)
    spawn(cube, WX(1050), WY(675), Z("Room_14") + 25, 50, 50, 50,
          "Details_M2/Room_14", "П_Ящик")
    spawn(cube, WX(1105), WY(670), Z("Room_14") + 40, 60, 50, 80,
          "Details_M2/Room_14", "П_Ящик")

    # ============ R10 склад химреагентов (22.3x15.8) ============
    # западные ряды горизонтальных бочек на поддонах
    for gy in (685, 725, 765, 805):
        spawn(cube, WX(320), WY(gy), Z("Room_10") + 8, 70, 200, 16,
              "Details_M2/Room_10", "П_Поддон")
        spawn(cyl, WX(320), WY(gy), Z("Room_10") + 55, 0.6, 0.6, 1.8,
              "Details_M2/Room_10", "П_Бочка_горизонтальная", rot=(90, 0, 0))
    # вертикальные баки и цилиндры
    for gy in (690, 742, 794):
        spawn(cyl, WX(378), WY(gy), Z("Room_10") + 125, 1.2, 1.2, 2.5,
              "Details_M2/Room_10", "П_Бак_вертикальный")
    for gy in (716, 768):
        spawn(cyl, WX(420), WY(gy), Z("Room_10") + 110, 0.8, 0.8, 2.2,
              "Details_M2/Room_10", "П_Цилиндр_вертикальный")
    # восточный пучок труб
    for gy in (680, 720, 760, 800):
        vertical_pipe("Room_10", 532, gy, Z("Room_10") + 40, Z("Room_10") + 320, 0.5)
    pipe_run("Room_10", (532, 670), (532, 810), 60, 0.6)
    # центр: стеллажи + опасные ящики
    for gy in (700, 762):
        spawn(cube, WX(465), WY(gy), Z("Room_10") + 75, 60, 180, 150,
              "Details_M2/Room_10", "П_Стеллаж")
    for i, gy in enumerate((795, 815)):
        spawn(cube, WX(440 + 50 * i), WY(gy), Z("Room_10") + 30, 50, 50, 60,
              "Details_M2/Room_10", "П_Ящик_опасный")
    wall_pipes("Room_10", z_list=(300,), diameter=0.4, sides="n")

    # ============ R10B: цистерна + щит + бочки + ящики ============
    spawn(cyl, WX(440), WY(885), Z("Room_10B") + 150, 1.8, 1.8, 3.0,
          "Details_M2/Room_10B", "П_Цистерна")
    spawn(cube, WX(316), WY(872), Z("Room_10B") + 60, 60, 40, 120,
          "Details_M2/Room_10B", "П_Щит")
    for bx, by in [(350, 930), (395, 940)]:
        spawn(cyl, WX(bx), WY(by), Z("Room_10B") + 45, 0.8, 0.8, 0.9,
              "Details_M2/Room_10B", "П_Бочка")
    for bx, by in [(330, 950), (370, 955), (410, 950)]:
        spawn(cube, WX(bx), WY(by), Z("Room_10B") + 25, 50, 50, 50,
              "Details_M2/Room_10B", "П_Ящик")
    vertical_pipe("Room_10B", 440, 872, Z("Room_10B") + 280, Z("Room_10B") + 320, 0.3)
    pipe_run("Room_10B", (440, 872), (440, 838), 300, 0.3)

    # ============ R11 насосная дренажной системы (23.2x15.3) ============
    # первый ряд: 4 насоса, подача с севера, отвод на южный коллектор
    for gx in (588, 648, 708, 768):
        spawn(cube, WX(gx), WY(700), Z("Room_11") + 10, 120, 90, 20,
              "System_M2/Room_11", "П_Насос_фундамент")
        spawn(cube, WX(gx), WY(700), Z("Room_11") + 45, 80, 60, 70,
              "System_M2/Room_11", "П_Насос_корпус")
        spawn(cyl, WX(gx), WY(700), Z("Room_11") + 115, 0.55, 0.55, 1.4,
              "System_M2/Room_11", "П_Насос_цилиндр")
        spawn(cyl, WX(gx), WY(668), Z("Room_11") + 45, 0.35, 0.35, 2.4,
              "System_M2/Room_11", "П_Насос_подача", rot=(90, 90, 0))
        spawn(cyl, WX(gx), WY(732), Z("Room_11") + 45, 0.35, 0.35, 2.4,
              "System_M2/Room_11", "П_Насос_отвод", rot=(90, 90, 0))
    # второй ряд поменьше
    for gx in (620, 680):
        spawn(cube, WX(gx), WY(762), Z("Room_11") + 8, 100, 80, 16,
              "System_M2/Room_11", "П_Насос_фундамент")
        spawn(cube, WX(gx), WY(762), Z("Room_11") + 40, 70, 55, 64,
              "System_M2/Room_11", "П_Насос_корпус")
    # сферический бак + коллектор
    sx_, sy_ = frac("Room_11", 0.86, 0.55)
    spawn(cyl, sx_, sy_, Z("Room_11") + 45, 0.4, 0.4, 0.9, "System_M2/Room_11", "П_Бак_стойка")
    spawn(sph, sx_, sy_, Z("Room_11") + 150, 1.5, 1.5, 1.5, "System_M2/Room_11", "П_Бак_сферический")
    x0, y0, x1, y1 = rect("Room_11")
    pipe_run("Room_11", (570, 735), (790, 735), 50, 0.6)
    for gx in (588, 648, 708, 768):
        vertical_pipe("Room_11", gx, 735, Z("Room_11") + 50, Z("Room_11") + 260, 0.3)
        spawn(cyl, WX(gx), WY(735), Z("Room_11") + 80, 0.4, 0.4, 0.4,
              "System_M2/Room_11", "П_Вентиль")
    wall_pipes("Room_11", z_list=(280,), diameter=0.6, sides="e")

    # ============ R12 технический коридор (18.7x16.2) ============
    for gy in (690, 740, 790):
        spawn(cube, WX(1005), WY(gy), Z("Room_12") + 100, 50, 60, 200,
              "Details_M2/Room_12", "П_Шкаф")
    spawn(cube, WX(1005), WY(835), Z("Room_12") + 90, 50, 30, 180,
          "Details_M2/Room_12", "П_Панель")
    cable_tray("Room_12", "n", z=260, width=0.35)
    cable_tray("Room_12", "s", z=260, width=0.35)
    # ярусы сегментами (северные двери x=880 и x=985, западная y=740, южная x=950)
    for z, d in ((140, 0.6), (220, 0.5)):
        pipe_run("Room_12", (820, 664), (868, 664), z, d)
        pipe_run("Room_12", (892, 664), (977, 664), z, d)
        pipe_run("Room_12", (820, 830), (930, 830), z, d)
        pipe_run("Room_12", (820, 664), (820, 725), z, d)
        pipe_run("Room_12", (820, 758), (820, 830), z, d)
        pipe_run("Room_12", (1018, 664), (1018, 830), z, d)
    for gy in (690, 770, 815):
        vertical_pipe("Room_12", 1018, gy, Z("Room_12") + 140, Z("Room_12") + 300, 0.25)
    for gy in (700, 790):
        spawn(cyl, WX(1018), WY(gy), Z("Room_12") + 160, 0.5, 0.5, 0.5,
              "System_M2/Room_12", "П_Вентиль")
    spawn(cube, WX(870), WY(808), Z("Room_12") + 40, 80, 50, 80,
          "Details_M2/Room_12", "П_Ящик_инструментальный")

    # ============ R15 очистной приёмок: вода + перила бассейна ============
    # (существующие объекты Room_15 не тронуты; вода трёх частей вокруг шахты
    # (618..692, 925..1045) и ограждение бассейна - по схеме "затоплен";
    # удаляются cleanup'ом по меткам П_Вода_/П_Бассейн_)
    for (wx0, wy0, wx1, wy1) in ((500, 885, 612, 1065), (698, 885, 780, 1065),
                                 (612, 1048, 698, 1065)):
        spawn(cube, WX((wx0 + wx1) / 2), WY((wy0 + wy1) / 2), Z("Room_15") + 25,
              (wx1 - wx0) * PX, (wy1 - wy0) * PX, 8,
              "Details_M2/Room_15", "П_Вода", mat_water)
    railing_line("Room_15", (500, 880), (640, 880), 0, label="Бассейн_ограждение")
    railing_line("Room_15", (690, 880), (780, 880), 0, label="Бассейн_ограждение")
    railing_line("Room_15", (500, 880), (500, 1060), 0, label="Бассейн_ограждение")
    railing_line("Room_15", (780, 880), (780, 1060), 0, label="Бассейн_ограждение")
    railing_line("Room_15", (500, 1060), (780, 1060), 0, label="Бассейн_ограждение")
    stats["water"] += 3
    stats["rail"] += 5

    # ============ R16 аварийный выход к промзоне (20.1x18.9) ============
    end_py, top = stair_run("Room_16", 960, 955, 1, label="Лестница_аварийная")
    stair_side_rail("Room_16", 938, 955, 1, label="Лестница_ограждение")
    stair_side_rail("Room_16", 982, 955, 1, label="Лестница_ограждение")
    spawn(sph, WX(1018), WY(905), Z("Room_16") + 120, 0.5, 0.5, 0.5,
          "System_M2/Room_16", "П_Запорный_клапан")
    vertical_pipe("Room_16", 1018, 905, Z("Room_16") + 120, Z("Room_16") + 200, 0.15)
    spawn(cube, WX(840), WY(870), Z("Room_16") + 45, 50, 30, 90,
          "Details_M2/Room_16", "П_Щит_аварийный")
    spawn(cube, WX(880), WY(900), Z("Room_16") + 25, 50, 50, 50,
          "Details_M2/Room_16", "П_Ящик")
    spawn(cyl, WX(850), WY(990), Z("Room_16") + 45, 0.8, 0.8, 0.9,
          "Details_M2/Room_16", "П_Бочка")
    wall_pipes("Room_16", z_list=(240,), diameter=0.5, sides="e")

