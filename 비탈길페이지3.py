import math
import tkinter as tk

# 초기 설정값 (총 10가지 변수)
INIT_PARAMS = {
    'slope': 10.0,        # 1. 경사각 (deg)
    'torso_angle': 10.0,  # 2. 상체 숙임각 (deg)
    'heel_dist': 8.0,     # 3. 발목 기준 뒤꿈치 길이 (cm)
    'toe_dist': 14.0,     # 4. 발목 기준 앞꿈치 길이 (cm)
    'lower_len': 45.0,    # 5. 하체 길이 (cm)
    'upper_len': 45.0,    # 6. 상체 길이 (cm)
    'lower_mass': 10.0,   # 7. 하체 무게 (kg)
    'upper_mass': 15.0,   # 8. 상체 무게 (kg)
    'lower_com': 22.0,    # 9. 발목에서 하체 무게중심까지 거리 (cm)
    'upper_com': 25.0,    # 10. 골반에서 상체 무게중심까지 거리 (cm)
}

# 고정 상수 (발바닥 두께)
FOOT_THICKNESS = 2.5


class RobotStabilitySim:

  def __init__(self, root):
    self.root = root
    self.root.title('로봇 경사면 안정성 시뮬레이터 (상·하체 및 발 세부 조절)')
    self.root.geometry('860x880')
    self.root.configure(bg='#f4f6f9')

    # 상단 상태 배너
    self.status_label = tk.Label(
        root, text='', font=('맑은 고딕', 12, 'bold'), pady=10
    )
    self.status_label.pack(fill='x', padx=20, pady=(10, 5))

    # 중앙 시뮬레이션 캔버스
    self.canvas = tk.Canvas(
        root,
        width=800,
        height=370,
        bg='white',
        highlightthickness=1,
        highlightbackground='#cccccc',
    )
    self.canvas.pack(padx=20, pady=5)

    # 하단 슬라이더 영역 (10개 배치)
    control_frame = tk.Frame(root, bg='#f4f6f9')
    control_frame.pack(fill='both', expand=True, padx=25, pady=2)

    slider_specs = [
        ('slope', '1. 경사각 (deg)', -30.0, 45.0, 0.5),
        ('torso_angle', '2. 상체 숙임각 (deg)', -30.0, 60.0, 0.5),
        ('heel_dist', '3. 발목~뒤꿈치 길이 (cm)', 2.0, 25.0, 0.5),
        ('toe_dist', '4. 발목~앞꿈치 길이 (cm)', 2.0, 30.0, 0.5),
        ('lower_len', '5. 하체 길이 (cm)', 20.0, 80.0, 1.0),
        ('upper_len', '6. 상체 길이 (cm)', 20.0, 80.0, 1.0),
        ('lower_mass', '7. 하체 무게 (kg)', 1.0, 50.0, 0.5),
        ('upper_mass', '8. 상체 무게 (kg)', 1.0, 50.0, 0.5),
        ('lower_com', '9. 발목~하체CoM 거리 (cm)', 5.0, 70.0, 0.5),
        ('upper_com', '10. 골반~상체CoM 거리 (cm)', 5.0, 70.0, 0.5),
    ]

    self.sliders = {}
    for key, label, vmin, vmax, res in slider_specs:
      row_frame = tk.Frame(control_frame, bg='#f4f6f9')
      row_frame.pack(fill='x', pady=1.2)

      lbl = tk.Label(
          row_frame,
          text=label,
          width=26,
          anchor='w',
          font=('맑은 고딕', 9),
          bg='#f4f6f9',
      )
      lbl.pack(side='left')

      scale = tk.Scale(
          row_frame,
          from_=vmin,
          to=vmax,
          resolution=res,
          orient='horizontal',
          length=480,
          bg='#f4f6f9',
          highlightthickness=0,
          command=lambda val: self.update_sim(),
      )
      scale.set(INIT_PARAMS[key])
      scale.pack(side='right', fill='x', expand=True)
      self.sliders[key] = scale

    # 초기화 버튼
    btn_reset = tk.Button(
        root,
        text='초기값으로 되돌리기',
        font=('맑은 고딕', 10, 'bold'),
        command=self.reset_params,
        bg='#e0e0e0',
        padx=15,
        pady=3,
    )
    btn_reset.pack(pady=(4, 10))

    self.update_sim()

  def reset_params(self):
    for key, val in INIT_PARAMS.items():
      self.sliders[key].set(val)
    self.update_sim()

  def update_sim(self):
    self.canvas.delete('all')

    slope_deg = self.sliders['slope'].get()
    torso_deg = self.sliders['torso_angle'].get()
    heel = self.sliders['heel_dist'].get()
    toe = self.sliders['toe_dist'].get()
    L_low = self.sliders['lower_len'].get()
    L_up = self.sliders['upper_len'].get()
    m_low = self.sliders['lower_mass'].get()
    m_up = self.sliders['upper_mass'].get()
    d_low_com = self.sliders['lower_com'].get()
    d_up_com = self.sliders['upper_com'].get()

    slope_rad = math.radians(slope_deg)
    torso_rad = math.radians(torso_deg)

    # --- 물리 좌표 계산 (지면 접지면 원점 기준, 하체 수직 고정) ---
    ankle_x = 0.0
    ankle_y = FOOT_THICKNESS

    # 골반(Hip) 위치
    hip_x = ankle_x
    hip_y = ankle_y + L_low

    # 머리 끝(Head) 위치
    head_x = hip_x + L_up * math.sin(torso_rad)
    head_y = hip_y + L_up * math.cos(torso_rad)

    # 하체 무게중심 (발목에서 d_low_com 거리)
    low_com_x = ankle_x
    low_com_y = ankle_y + d_low_com

    # 상체 무게중심 (골반에서 상체 기울기 방향으로 d_up_com 거리)
    up_com_x = hip_x + d_up_com * math.sin(torso_rad)
    up_com_y = hip_y + d_up_com * math.cos(torso_rad)

    # 전체 무게중심 (Total CoM)
    total_mass = m_low + m_up
    tot_com_x = (m_low * low_com_x + m_up * up_com_x) / total_mass
    tot_com_y = (m_low * low_com_y + m_up * up_com_y) / total_mass

    # ZMP 지면 투영 위치 (경사각 반영)
    proj_x = tot_com_x - tot_com_y * math.tan(slope_rad)

    # 수직항력 및 경사 하중 (N)
    g = 9.81
    normal_force = total_mass * g * math.cos(slope_rad)
    slope_force = total_mass * g * abs(math.sin(slope_rad))

    # 화면 좌표 변환 함수 (전체 길이에 맞춰 스케일 자동 조정)
    cx, cy = 400, 305
    total_len = L_low + L_up
    scale = min(2.9, 250.0 / max(total_len, 40.0))

    def to_screen(lx, ly):
      rx = lx * math.cos(slope_rad) - ly * math.sin(slope_rad)
      ry = lx * math.sin(slope_rad) + ly * math.cos(slope_rad)
      return cx + rx * scale, cy - ry * scale

    # 격자선
    for x in range(0, 801, 40):
      self.canvas.create_line(x, 0, x, 370, fill='#f0f0f0')
    for y in range(0, 371, 40):
      self.canvas.create_line(0, y, 800, y, fill='#f0f0f0')

    # 경사면
    g1x, g1y = to_screen(-150, 0)
    g2x, g2y = to_screen(150, 0)
    self.canvas.create_polygon(
        g1x, g1y, g2x, g2y, g2x, 450, g1x, 450, fill='#e9ecef', outline=''
    )
    self.canvas.create_line(g1x, g1y, g2x, g2y, fill='#555555', width=3)

    # 발 (두께 고정, 발목 기준 앞뒤 길이 반영)
    f_bl_x, f_bl_y = to_screen(-heel, 0)
    f_br_x, f_br_y = to_screen(toe, 0)
    f_tr_x, f_tr_y = to_screen(toe, FOOT_THICKNESS)
    f_tl_x, f_tl_y = to_screen(-heel, FOOT_THICKNESS)
    self.canvas.create_polygon(
        f_bl_x,
        f_bl_y,
        f_br_x,
        f_br_y,
        f_tr_x,
        f_tr_y,
        f_tl_x,
        f_tl_y,
        fill='#0066cc',
        outline='#004499',
        width=2,
    )

    # 로봇 다리 및 상체 (각 부위 무게에 따라 두께 반영)
    low_thick = max(4, min(11, int(4 + m_low * 0.14)))
    up_thick = max(4, min(12, int(4 + m_up * 0.14)))

    ax, ay = to_screen(ankle_x, ankle_y)
    hipx, hipy = to_screen(hip_x, hip_y)
    headx, heady = to_screen(head_x, head_y)

    self.canvas.create_line(ax, ay, hipx, hipy, fill='#222222', width=low_thick)
    self.canvas.create_line(
        hipx, hipy, headx, heady, fill='#222222', width=up_thick
    )

    # 관절 및 머리
    self.canvas.create_oval(ax - 5, ay - 5, ax + 5, ay + 5, fill='black')
    self.canvas.create_oval(
        hipx - 6, hipy - 6, hipx + 6, hipy + 6, fill='black'
    )
    self.canvas.create_oval(
        headx - 10, heady - 10, headx + 10, heady + 10, fill='#333333'
    )

    # 무게중심 (CoM) 및 투영선
    lcx, lcy = to_screen(low_com_x, low_com_y)
    ucx, ucy = to_screen(up_com_x, up_com_y)
    tcx, tcy = to_screen(tot_com_x, tot_com_y)
    px, py = to_screen(proj_x, 0)

    self.canvas.create_line(tcx, tcy, px, py, fill='red', width=2, dash=(5, 3))
    self.canvas.create_oval(
        px - 4, py - 4, px + 4, py + 4, fill='red', outline='red'
    )

    self.canvas.create_oval(
        lcx - 5, lcy - 5, lcx + 5, lcy + 5, fill='#2ca02c', outline='white'
    )
    self.canvas.create_oval(
        ucx - 5, ucy - 5, ucx + 5, ucy + 5, fill='#ff7f0e', outline='white'
    )
    self.canvas.create_polygon(
        tcx,
        tcy - 8,
        tcx + 8,
        tcy,
        tcx,
        tcy + 8,
        tcx - 8,
        tcy,
        fill='red',
        outline='black',
    )

    # 범례 및 요약 수치
    self.canvas.create_text(
        20,
        12,
        anchor='nw',
        text='하체 CoM(초록)   상체 CoM(주황)   전체 CoM(빨강)   발(파랑)',
        font=('맑은 고딕', 9),
        fill='#444444',
    )
    info_text = (
        f'총 중량: {total_mass:.1f} kg  |  총 신장: {total_len:.0f} cm  |  발'
        f' 길이: {heel + toe:.1f} cm (-{heel:.1f} ~ +{toe:.1f})'
    )
    self.canvas.create_text(
        20,
        32,
        anchor='nw',
        text=info_text,
        font=('맑은 고딕', 9, 'bold'),
        fill='#2b579a',
    )

    # 상단 상태 배너 업데이트
    if -heel <= proj_x <= toe:
      margin = min(toe - proj_x, proj_x - (-heel))
      self.status_label.config(
          text=(
              f'[ 안정 (STABLE) ]   여유 거리: {margin:.2f} cm  |  투영 위치:'
              f' {proj_x:.2f} cm  |  수직항력: {normal_force:.1f} N'
          ),
          bg='#d4edda',
          fg='#155724',
      )
    else:
      direction = (
          '앞으로 전복 (앞꿈치 이탈)' if proj_x > toe else '뒤로 전복 (뒤꿈치 이탈)'
      )
      self.status_label.config(
          text=(
              f'[ 불안정 - {direction} ]   투영 위치: {proj_x:.2f} cm  |  경사'
              f' 하중: {slope_force:.1f} N'
          ),
          bg='#f8d7da',
          fg='#721c24',
      )


if __name__ == '__main__':
  root = tk.Tk()
  app = RobotStabilitySim(root)
  root.mainloop()
