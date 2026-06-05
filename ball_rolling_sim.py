import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# --- 1. 사용자로부터 초기 각속도 입력 받기 ---
try:
    print("="*50)
    print(" [논문 기반] 탁자에서 굴러 떨어지는 공의 물리 시뮬레이션 (위치 & 각속도)")
    print(" - 낮은 속도 예시 (논문 Fig. 3): 8.65 rad/s")
    print(" - 높은 속도 예시 (논문 Fig. 4): 24.2 ~ 30.0 rad/s")
    print("="*50)
    omega_i = float(input("공의 초기 각속도(rad/s)를 입력하세요: "))
except ValueError:
    print("올바른 숫자를 입력하지 않아 기본값인 8.65 rad/s로 설정합니다.")
    omega_i = 8.65

# --- 2. 물리적 상수 및 환경 설정 ---
g = 9.81          # 중력 가속도 (m/s^2)
R = 0.0125        # 공의 반지름 (m) - 직경 2.5cm 반영 [cite: 150]
h_table = 1.0     # 탁자 높이 (m)
x_edge = 0.0      # 탁자 가장자리 위치 (m)

v_i = omega_i * R # 수평 초기 속도
threshold = 28.0  # 킥 현상이 일어나는 논문 기준 임계 각속도 (rad/s) [cite: 203]

# 애니메이션 시간축 데이터 생성
t_max = 0.45
frames = 120
t_series = np.linspace(0, t_max, frames)

# --- 3. 입력 조건에 따른 궤적 및 각속도 데이터 계산 ---
# 1) 실제 데이터 계산 (위치 및 각속도)
if omega_i < threshold:
    has_kick = True
    v_actual = v_i * 1.35  # 킥 현상으로 인한 수평 속도 증가 반영
    # 낮은 속도일 때: 탁자를 떠나며 각속도가 증가함 (논문 Fig. 3 패턴 반영) 
    omega_actual_series = np.where(t_series < 0.15, omega_i, omega_i + (16.2 - omega_i) * (t_series - 0.15) / 0.15)
    omega_actual_series = np.clip(omega_actual_series, omega_i, 16.2) # 논문 최종 각속도 16.2 rad/s 부근 수렴 [cite: 169]
else:
    has_kick = False
    v_actual = v_i
    # 높은 속도일 때: 킥 현상이 없어 각속도가 일정하게 유지됨 (논문 Fig. 4 패턴 반영) 
    omega_actual_series = np.full_like(t_series, omega_i)

x_act_all = x_edge + v_actual * t_series
y_act_all = h_table - 0.5 * g * t_series**2

# 바닥(y=0)에 닿는 순간까지만 데이터 제한
land_idx = np.where(y_act_all <= 0)[0]
if len(land_idx) > 0:
    end_frame = land_idx[0] + 1
else:
    end_frame = frames

t_series = t_series[:end_frame]
x_act_all = x_act_all[:end_frame]
y_act_all = y_act_all[:end_frame]
omega_actual_series = omega_actual_series[:end_frame]

# 2) 낮은 속도일 때의 이론적 예상 데이터 (No kick)
if has_kick:
    x_the_all = x_edge + v_i * t_series
    y_the_all = h_table - 0.5 * g * t_series**2
    omega_theory_series = np.full_like(t_series, omega_i) # 이론적으로는 각속도 변화 없음

# --- 4. 시각화 그래프 및 레이아웃 설정 (1행 2열 구조) ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

# [좌측 그래프: 실시간 위치 궤적]
ax1.plot([-0.05, 0], [h_table, h_table], color='darkgray', linewidth=4, label='Table Top')
ax1.axhline(0, color='black', linewidth=2)
ax1.axvline(0, color='gray', linestyle=':', alpha=0.5)

if has_kick:
    line_theory, = ax1.plot([], [], 'k--', linewidth=1.5, label='Theoretical (No Kick)')
    line_actual, = ax1.plot([], [], 'r-', linewidth=2.5, label='Actual (With Kick)')
    ball, = ax1.plot([], [], 'o', color='darkorange', markersize=12, label='Rolling Ball')
    ax1.set_title(f'Ball Trajectory ($\omega_i$ = {omega_i} rad/s)\nKick Phenomenon Occurs')
else:
    line_actual, = ax1.plot([], [], 'b-', linewidth=2.5, label='Actual Path (No Kick)')
    ball, = ax1.plot([], [], 'o', color='darkorange', markersize=12, label='Rolling Ball')
    ax1.set_title(f'Ball Trajectory ($\omega_i$ = {omega_i} rad/s)\nNo Kick Phenomenon')

ax1.set_xlabel('Horizontal Distance (m)')
ax1.set_ylabel('Vertical Height (m)')
ax1.set_xlim(-0.03, max(0.3, x_act_all[-1] + 0.05))
ax1.set_ylim(-0.1, 1.2)
ax1.grid(True, alpha=0.3)
ax1.legend(loc='upper right')

# [우측 그래프: 실시간 각속도 변화]
if has_kick:
    omega_line_theory, = ax2.plot([], [], 'k--', linewidth=1.5, label='Theoretical $\omega$ (Constant)')
    omega_line_actual, = ax2.plot([], [], 'r-', linewidth=2.5, label='Actual $\omega$ (Data Fit)')
    ax2.set_ylabel('Angular Velocity $\omega$ (rad/s)')
    ax2.set_ylim(0, 20)
else:
    omega_line_actual, = ax2.plot([], [], 'b-', linewidth=2.5, label='Actual $\omega$ (Constant)')
    ax2.set_ylabel('Angular Velocity $\omega$ (rad/s)')
    ax2.set_ylim(0, max(40, omega_i + 10))

ax2.set_title('Real-time Angular Velocity ($\omega$) Change')
ax2.set_xlabel('Time (s)')
ax2.set_xlim(0, t_series[-1] + 0.05)
ax2.grid(True, alpha=0.3)
ax2.legend(loc='lower right')

# --- 5. 실시간 애니메이션 프레임 업데이트 함수 ---
def update(frame):
    # 1) 좌측 위치 궤적 업데이트
    x_act = x_act_all[:frame]
    y_act = y_act_all[:frame]
    line_actual.set_data(x_act, y_act)
    if len(x_act) > 0:
        ball.set_data([x_act[-1]], [y_act[-1]])
    
    # 2) 우측 각속도 그래프 업데이트
    t_curr = t_series[:frame]
    w_act = omega_actual_series[:frame]
    omega_line_actual.set_data(t_curr, w_act)
    
    # 낮은 속도(킥 발생) 시 이론 데이터 라인들도 함께 업데이트
    if has_kick:
        x_the = x_the_all[:frame]
        y_the = y_the_all[:frame]
        line_theory.set_data(x_the, y_the)
        
        w_the = omega_theory_series[:frame]
        omega_line_theory.set_data(t_curr, w_the)
        return line_actual, ball, line_theory, omega_line_actual, omega_line_theory
        
    return line_actual, ball, omega_line_actual

# 애니메이션 구동
ani = animation.FuncAnimation(
    fig, update, frames=len(t_series)+1, interval=25, blit=True, repeat=False
)

plt.tight_layout()
plt.show()