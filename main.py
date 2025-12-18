
import tkinter as tk
import random

class CanvasObject:
    def __init__(self, canvas):
        self._canvas = canvas

    def draw(self):
        """자식 클래스에서 반드시 구현해야 하는 메서드"""
        raise NotImplementedError("draw() must be implemented in subclass.")


class Banner(CanvasObject):
    def __init__(self, canvas, text, x, y, size=16):
        super().__init__(canvas)
        
        # 좌표, 텍스트, 폰트 크기 등을 저장
        self._x, self._y = x, y
        self._text = text
        self._size = size
        self._item_id = None  # create_text() 로 생성된 텍스트 객체 ID

    def draw(self):
        """Canvas에 텍스트 객체를 한 번만 생성"""
        self._item_id = self._canvas.create_text(
            self._x, self._y,
            text=self._text,
            font=("Consolas", self._size, "bold"),
            fill="#f1f5f9"
        )
    def set_text(self, text):
        """배너에 표시되는 텍스트를 변경"""
        self._text = text
        self._canvas.itemconfig(self._item_id, text=self._text)


class Cell(CanvasObject):
    def __init__(self, canvas, r, c, text_color="#ffffff", rect_color="#ffffff"):   
        CELL_SIZE = 90
        GAP = 10
        MARGIN = 16
        
        super().__init__(canvas)
        # 행/열 인덱스
        self._r = r
        self._c = c

        # 좌상단 / 우하단 좌표 계산
        self._x0 = MARGIN + c * (GAP + CELL_SIZE)
        self._y0 = 106 + r * (GAP + CELL_SIZE)
        self._x1 = self._x0 + CELL_SIZE
        self._y1 = self._y0 + CELL_SIZE

        self._text_color = text_color
        self._rect_color = rect_color

        self._number = None      # 이 셀에 배정된 숫자 (없으면 None)
        self._text_id = None     # 숫자 텍스트 객체 ID
        self._rect_id = None     # 사각형 객체 ID

    def draw(self): #1회 호출
        """숫자를 표시할 텍스트 객체와 흰색 사각형 객체를 한 번만 생성"""
        self._text_id = self._canvas.create_text(
            (self._x0 + self._x1) // 2, (self._y0 + self._y1) // 2,
            text="",
            font=("Consolas", 28, "bold"),
            fill=self._text_color)
        self._rect_id = self._canvas.create_rectangle(
            self._x0, self._y0,
            self._x1, self._y1,
            fill=self._rect_color,
            state="hidden")

    def set_number(self, number):
        """이 셀에 배치될 숫자를 설정"""
        self._number = number

    def get_number(self):
        """이 셀에 저장된 숫자를 반환"""
        return self._number

    def show_number(self):
        """텍스트 객체에 숫자를 표시"""
        self._canvas.itemconfig(self._text_id, text=self.get_number())

    def hide_number(self):
        """텍스트 객체의 내용을 빈 문자열로 바꿔 숫자 숨김"""
        self._canvas.itemconfig(self._text_id, text="")

    def show_rect(self):
        """흰색 사각형의 상태를 변경하여 표시"""
        self._canvas.itemconfig(self._rect_id, state="normal")

    def hide_rect(self):
        """흰색 사각형의 상태를 변경하여 숨김"""
        self._canvas.itemconfig(self._rect_id, state="hidden")

    def reset(self):
        """셀을 초기상태로 변경"""
        self.set_number(None)
        self.hide_number()
        self.hide_rect()

    def contains(self, x, y):
        """좌표 (x, y)가 이 셀 영역 안에 있으면 True, 아니면 False 반환"""
        if self._x0 <= x <= self._x1 and self._y0 <= y <= self._y1:
            return True
        else:
            return False

class ChimpTestGame:
    def __init__(self, root):
        self._root = root
               
        # 게임 화면 크기, 상태, 점수 등 초기 설정
        self._width = 822
        self._height = 612

        # Canvas 생성
        self._canvas = tk.Canvas(root, width=self._width, height=self._height, bg="#1e293b")
        self._canvas.pack()

        # 게임 진행을 위한 상태 변수들
        self._state = "idle"          # "idle", "show", "input"
        self._score = 0
        self._lives = 3
        self._sequence_length = 4
        self._expect_next = 1

        # 셀 / 배너 관련 변수
        self._cells = []      # 40개의 Cell 객체
        self._sequence = []   # 이번 라운드에서 숫자가 배정된 셀들
        self._banner = None   # 상단 메시지 배너
        self._hud = None      # 점수/기회 HUD 배너

        # TODO: Banner, HUD, Cell 초기화 및 draw() 호출
        #  - self._banner = Banner(...)
        #  - self._hud = Banner(...)
        #  - 셀 5x8 생성 후 self._cells 에 추가
        self._banner = Banner(self._canvas, "Press SPACE to Start", 
                              self._width // 2, 28)
        self._hud = Banner(self._canvas, f"Score: {self._score}   Lives: {self._lives}", 
                           self._width // 2, 58, size=14)
        self._banner.draw()
        self._hud.draw()

        for r in range(5):
            for c in range(8):
                cell = Cell(self._canvas, r, c)
                cell.draw()
                self._cells.append(cell)

        # 이벤트 바인딩
        root.bind("<space>", self.start_game)
        self._canvas.bind("<Button-1>", self.on_click)

    # -----------------------------------------------------------------
    # 아래 모든 메서드는 과제 문서를 참고하여 직접 구현합니다.
    # -----------------------------------------------------------------
    def update_hud(self):
        """현재 점수와 남은 기회를 HUD 배너에 반영"""
        self._hud.set_text(f"Score: {self._score}   Lives: {self._lives}")
   
    def start_game(self, event):
        """게임 시작 또는 재시작 (idle 상태에서만 동작)"""
        if self._state != "idle":
            return
        # 변수 초기화
        self._score = 0
        self._lives = 3
        self._sequence_length = 4
        self._expect_next = 1
        # HUD 업데이트
        self.update_hud()
        # 새 라운드 시작
        self.start_round()



    def start_round(self):
        """새 라운드를 시작하고 숫자를 1초 보여준 뒤 input 단계로 넘김"""
        # 이전 라운드의 셀 초기화
        for seq_cell in self._sequence:
                seq_cell.reset()
        self._expect_next = 1
        # 상태를 show로 변경하고 숫자 시퀀스 생성 및 표시
        self._banner.set_text("Memorize the numbers...")
        self._state = "show"
        self.build_sequence()
        self._canvas.after(1000, self.start_input)
        

    def start_input(self):
        """숫자를 숨기고 사각형을 표시한 뒤 input 상태로 전환"""
        self._banner.set_text("Click 1 -> 2 -> ... in order!")
        for seq_cell in self._sequence:
            seq_cell.hide_number()
            seq_cell.show_rect()
        self._state = "input"

    def build_sequence(self):
        """이번 라운드에서 사용할 숫자 시퀀스를 무작위 셀에 배정"""
        self._sequence = random.sample(self._cells, self._sequence_length)
        for i, cell in enumerate(self._sequence):
            cell.set_number(i + 1)
            cell.show_number()

    def on_click(self, event):
        """input 상태에서 마우스 클릭 처리"""
        if self._state != "input":
            return
        for seq_cell in self._sequence[self._expect_next - 1:]:
            # 클릭한 좌표가 셀 영역 안에 있는지 확인
            if seq_cell.contains(event.x, event.y):
                # 올바른 셀을 클릭했는지 검사
                if self._expect_next == seq_cell.get_number():
                    seq_cell.hide_rect()
                    seq_cell.show_number()
                    self._score += 1
                    self.update_hud()
                    self._expect_next += 1
                    # 시퀀스의 마지막 숫자인지 확인
                    if self._expect_next > self._sequence_length:
                        self._sequence_length = min(10, self._sequence_length + 1)
                        self.start_round()
                # 잘못된 셀을 클릭한 경우
                else:
                    self.fail_round()
                #  클릭한 셀을 찾았으므로 루프 종료
                break

    def fail_round(self):
        """라운드 실패 처리: 기회 차감, 게임 오버/재도전 처리"""
        self._lives -= 1
        self.update_hud()
        if self._lives == 0:
            self._state = "idle"
            self._banner.set_text("Game Over! SPACE to Restart")
            for seq_cell in self._sequence:
                seq_cell.reset()
        else:
            self._expect_next = 1
            self._banner.set_text("Try again! Watch carefully...")
            self.start_round()


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Chimp Memory Test (학번: 20250672)") # 프로그램 이름 설정(본인 학번으로 수정)
    game = ChimpTestGame(root) # 게임 인스턴스 생성
    root.mainloop()            # 이벤트 루프 시작
