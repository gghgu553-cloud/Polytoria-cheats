import tkinter as tk
import pymem
import pymem.process

# 1. Мульти-указатели на СКОРОСТЬ (оффсет 0x5BC)
speed_pointers = [
    (0x026BFB08, [0x8,  0x10, 0x18,  0x5BC]),
    (0x026BFB08, [0x8,  0x60, 0x18,  0x5BC]),
    (0x026BF9E8, [0x80, 0x78, 0x8,   0x5BC]),
    (0x026BFE38, [0x30, 0x88, 0x20,  0x5BC]),
    (0x026BFBB8, [0x8,  0x58, 0x28,  0x5BC]),
]

# 2. Мульти-указатели на СИЛУ ПРЫЖКА (оффсет 0x45C)
jump_pointers = [
    (0x026BFB08, [0x8,  0x10, 0x18, 0x45C]),
    (0x026BFB08, [0x8,  0x60, 0x18, 0x45C]),
    (0x026BF9E8, [0x80, 0x78, 0x8,  0x45C]),
    (0x026BFE38, [0x30, 0x88, 0x20, 0x45C]),
    (0x026BFBB8, [0x8,  0x58, 0x28, 0x45C]),
]

# 3. Мульти-указатели на СТАМИНУ (оффсет 0x5C0)
stamina_pointers = [
    (0x026BFB08, [0x8,  0x10, 0x18, 0x5C0]),
    (0x026BFB08, [0x8,  0x60, 0x18, 0x5C0]),
    (0x026BF9E8, [0x80, 0x78, 0x8,  0x5C0]),
    (0x026BFE38, [0x30, 0x88, 0x20, 0x5C0]),
    (0x026BFBB8, [0x8,  0x58, 0x28, 0x5C0]),
]

def write_val(pointers, val):
    ok = 0
    found_game = False
    for proc in pymem.process.list_processes():
        if proc.szExeFile.decode('utf-8', errors='ignore').lower() == "polytoria client.exe":
            try:
                pm = pymem.Pymem(proc.th32ProcessID)
                base = pymem.process.module_from_name(pm.process_handle, "Polytoria.dll").lpBaseOfDll
                found_game = True
            except Exception:
                continue

            for b_off, offsets in pointers:
                try:
                    addr = pm.read_ulonglong(base + b_off)
                    for off in offsets[:-1]:
                        addr = pm.read_ulonglong(addr + off)
                    pm.write_float(addr + offsets[-1], val)
                    ok += 1
                except Exception:
                    pass
    return found_game, ok

def apply(pointers, entry, label):
    try:
        val = float(entry.get().replace(',', '.'))
    except ValueError:
        status.config(text="Ошибка: введите число!", fg="red")
        return

    found_game, ok = write_val(pointers, val)
    if not found_game:
        status.config(text="Игра не найдена!", fg="red")
    else:
        status.config(text=f"{label}: {val} ({ok}/{len(pointers)})", fg="green" if ok > 0 else "red")

def stamina_loop():
    """Фоновый цикл заморозки стамины каждые 100 мс."""
    if stamina_var.get():
        write_val(stamina_pointers, 3.0)
    root.after(100, stamina_loop)

# --- Компактное окно ---
root = tk.Tk()
root.title("Polytoria Trainer")
root.resizable(False, False)
root.attributes("-topmost", True)

frame = tk.Frame(root)
frame.pack(pady=(8, 4), padx=8, fill="x")

# Скорость
f1 = tk.Frame(frame)
f1.pack(side="left", padx=(0, 8))
tk.Label(f1, text="Скорость:", font=("Arial", 9, "bold")).pack(anchor="w")
row1 = tk.Frame(f1)
row1.pack()
e_speed = tk.Entry(row1, font=("Arial", 10), justify="center", width=6)
e_speed.insert(0, "16")
e_speed.pack(side="left", padx=(0, 3))
e_speed.bind('<Return>', lambda e: apply(speed_pointers, e_speed, "Скорость"))
tk.Button(row1, text="Ок", font=("Arial", 8), command=lambda: apply(speed_pointers, e_speed, "Скорость"), width=4).pack(side="left")

# Прыжок
f2 = tk.Frame(frame)
f2.pack(side="right")
tk.Label(f2, text="Прыжок:", font=("Arial", 9, "bold")).pack(anchor="w")
row2 = tk.Frame(f2)
row2.pack()
e_jump = tk.Entry(row2, font=("Arial", 10), justify="center", width=6)
e_jump.insert(0, "50")
e_jump.pack(side="left", padx=(0, 3))
e_jump.bind('<Return>', lambda e: apply(jump_pointers, e_jump, "Прыжок"))
tk.Button(row2, text="Ок", font=("Arial", 8), command=lambda: apply(jump_pointers, e_jump, "Прыжок"), width=4).pack(side="left")

# Галочка бесконечной стамины
stamina_var = tk.BooleanVar(value=False)
tk.Checkbutton(
    root, 
    text="Бесконечная стамина (3)", 
    variable=stamina_var, 
    font=("Arial", 8, "bold"),
    fg="#0066cc"
).pack(pady=(2, 2))

status = tk.Label(root, text="Готово", font=("Arial", 8), fg="gray")
status.pack(pady=(1, 6))

stamina_loop()
root.mainloop()
