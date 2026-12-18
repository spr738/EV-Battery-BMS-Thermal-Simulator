"""Educational 8-cell series-pack SOC and lumped thermal simulation; synthetic parameters only."""
from dataclasses import dataclass

@dataclass
class Cell:
    capacity_ah: float = 5.0
    resistance_ohm: float = 0.025
    thermal_capacity_j_per_c: float = 900.0
    thermal_resistance_c_per_w: float = 1.8
    soc: float = 0.80
    temp_c: float = 25.0

def step(cell, current_a, dt_s, ambient_c=25.0):
    cell.soc = max(0.0, min(1.0, cell.soc - current_a * dt_s / (3600 * cell.capacity_ah)))
    heat_w = current_a**2 * cell.resistance_ohm
    cell.temp_c += (heat_w - (cell.temp_c-ambient_c)/cell.thermal_resistance_c_per_w) * dt_s / cell.thermal_capacity_j_per_c
    voltage = 3.0 + 1.2*cell.soc - current_a*cell.resistance_ohm
    return voltage, heat_w

def main():
    cells=[Cell(soc=0.82-i*0.006) for i in range(8)]
    print("min pack V | max cell C | min SOC % | BMS status")
    for minute in range(0, 61):
        current=12.0 if minute < 40 else -6.0
        vals=[step(c,current,60) for c in cells]
        pack_v=sum(v for v,_ in vals)
        status="LIMIT: low SOC" if min(c.soc for c in cells)<0.15 else "LIMIT: temperature" if max(c.temp_c for c in cells)>45 else "OK"
        if minute % 5 == 0: print(f"{pack_v:10.2f} | {max(c.temp_c for c in cells):10.1f} | {min(c.soc for c in cells)*100:9.1f} | {status}")
if __name__ == "__main__": main()
