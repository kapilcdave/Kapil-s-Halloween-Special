import curses
import random
import time

skull_frames = [
    [
        r"    .----------.    ",
        r"   /            \  ",
        r"  |              |  ",
        r"  |,  .-.  .-.  ,|  ",
        r"  | )(__/  \__)( |  ",
        r"  |/     /\     \|  ",
        r"  (_     ^^     _)  ",
        r"   \__|IIIIII|__/   ",
        r"    | \IIIIII/ |    ",
        r"    \          /    ",
        r"     `--------`     "
    ],
    [
        r"    .----------.    ",
        r"   /            \  ",
        r"  |              |  ",
        r"  |, ---    --- ,|  ",
        r"  |  XXX    XXX  |  ",
        r"  |/     /\     \|  ",
        r"  (_     ^^     _)  ",
        r"   \__|IIIIII|__/   ",
        r"    | \IIIIII/ |    ",
        r"    \          /    ",
        r"     `--------`     "
    ]
]

pumpkin_frames = [
    [
        r"    .-------.     ",
        r"   /  o  o   \    ",
        r"  /    >O<    \   ",
        r"  |  \_____/  |  ",
        r"   \_________/   ",
        r"      \|||/      ",
        r"                   "
    ],
    [
        r"    .-------.     ",
        r"   /  >  <   \    ",
        r"  /    ---    \   ",
        r"  |  \_____/  |  ",
        r"   \_________/   ",
        r"      \|||/      ",
        r"                   "
    ]
]

ghost_frames = [
    [
        r"              ",
        r"   .-----.    ",
        r"  / (o -) \   ",
        r" |    u    |  ",
        r" |         |  ",
        r" /         \  ",
        r" /         \  ",
        r" |         |  ",
        r"  vvvvvvvvv   "
    ],
    [
        r"              ",
        r"   .-----.    ",
        r"  / (o o) \   ",
        r" |    O    |  ",
        r" |         |  ",
        r" /         \  ",
        r" /         \  ",
        r" |         |  ",
        r"  vvvvvvvvv   "
    ],
]

TITLE_ART = [
    "█████                ████  ████                                                        ",
    "▒▒███                ▒▒███ ▒▒███                                                       ",
    " ▒███████    ██████   ▒███  ▒███   ██████  █████ ███ █████  ██████   ██████  ████████  ",
    " ▒███▒▒███  ▒▒▒▒▒███  ▒███  ▒███  ███▒▒███▒▒███ ▒███▒▒███  ███▒▒███ ███▒▒███▒▒███▒▒███ ",
    " ▒███ ▒███   ███████  ▒███  ▒███ ▒███ ▒███ ▒███ ▒███ ▒███ ▒███████ ▒███████  ▒███ ▒███ ",
    " ▒███ ▒███  ███▒▒███  ▒███  ▒███ ▒███ ▒███ ▒▒███████████  ▒███▒▒▒  ▒███▒▒▒   ▒███ ▒███ ",
    " ████ █████▒▒████████ █████ █████▒▒██████   ▒▒████▒████   ▒▒██████ ▒▒██████  ████ █████",
    "                                                                                       ",
    "                                                                  ",
]

class Character:
    def __init__(self, frames, x, y, vx, vy, color):
        self.frames = frames
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.frame_index = 0
        self.width = max(len(line) for line in self.frames[0])
        self.height = len(self.frames[0])
        self.last_frame_update = time.time()
        self.color = color

    def update_position(self, max_x, max_y, title_box):
        next_x = self.x + self.vx
        next_y = self.y + self.vy

        if next_x < 0 or next_x + self.width > max_x:
            self.vx *= -1
        if next_y < 0 or next_y + self.height > max_y:
            self.vy *= -1

        title_x, title_y, title_w, title_h = title_box
        if (self.x + self.width > title_x and self.x < title_x + title_w and
                self.y + self.height > title_y and self.y < title_y + title_h):
       
            if self.x + self.width > title_x and self.x < title_x:
                self.vx *= -1
            elif self.x < title_x + title_w and self.x + self.width > title_x + title_w:
                self.vx *= -1
            if self.y + self.height > title_y and self.y < title_y:
                self.vy *= -1
            elif self.y < title_y + title_h and self.y + self.height > title_y + title_h:
                self.vy *= -1

        self.x += self.vx
        self.y += self.vy


    def update_frame(self):
        if time.time() - self.last_frame_update > 1:
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.last_frame_update = time.time()

    def draw(self, pad):
        frame = self.frames[self.frame_index]
        pad.attron(curses.color_pair(self.color))
        for i, line in enumerate(frame):
            if 0 <= self.y + i < curses.LINES and 0 <= self.x < curses.COLS:
                 pad.addstr(int(self.y + i), int(self.x), line)
        pad.attroff(curses.color_pair(self.color))

def check_collision(char1, char2):
    # Simple AABB collision detection
    return (char1.x < char2.x + char2.width and
            char1.x + char1.width > char2.x and
            char1.y < char2.y + char2.height and
            char1.y + char1.height > char2.y)

def main(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(1)
    stdscr.timeout(100)
    max_y, max_x = stdscr.getmaxyx()

    pad = curses.newpad(max_y, max_x)


    if max_y < 25 or max_x < 80:
        stdscr.clear()
        stdscr.addstr(0, 0, "Terminal window is too small. Please resize to at least 80x25 and try again.")
        stdscr.refresh()
        time.sleep(3)
        return

    curses.start_color()
    curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLACK)
    if curses.can_change_color():
        curses.init_color(8, 1000, 647, 0) 
        curses.init_pair(2, 8, curses.COLOR_BLACK)
    else:
        curses.init_pair(2, curses.COLOR_YELLOW, curses.COLOR_BLACK) 
    curses.init_pair(3, curses.COLOR_MAGENTA, curses.COLOR_BLACK)


    title_height = len(TITLE_ART)
    title_width = max(len(line) for line in TITLE_ART)
    title_y = (max_y - title_height) // 2
    title_x = (max_x - title_width) // 2
    title_box = (title_x, title_y, title_width, title_height)

    characters = [
        Character(skull_frames, random.randint(0, max_x - 20), random.randint(0, max_y - 12), random.choice([-0.5, 0.5]), random.choice([-0.25, 0.25]), 1),
        Character(pumpkin_frames, random.randint(0, max_x - 20), random.randint(0, max_y - 8), random.choice([-0.5, 0.5]), random.choice([-0.25, 0.25]), 2),
        Character(ghost_frames, random.randint(0, max_x - 15), random.randint(0, max_y - 10), random.choice([-0.5, 0.5]), random.choice([-0.25, 0.25]), 3)
    ]

    while True:
        if stdscr.getch() != -1:
            break

        pad.clear()

        pad.attron(curses.color_pair(2)) 
        for i, line in enumerate(TITLE_ART):
            line_x = (max_x - len(line)) // 2
            pad.addstr(title_y + i, line_x, line)
        pad.attroff(curses.color_pair(2)) 


        for char in characters:
            char.update_position(max_x, max_y, title_box)
            char.update_frame()


        for i in range(len(characters)):
            for j in range(i + 1, len(characters)):
                char1 = characters[i]
                char2 = characters[j]
                if check_collision(char1, char2):
                  
                    char1.vx, char2.vx = char2.vx, char1.vx
                    char1.vy, char2.vy = char2.vy, char1.vy
                   
                    char1.update_position(max_x, max_y, title_box)
                    char2.update_position(max_x, max_y, title_box)


        for char in characters:
            char.draw(pad)

        pad.refresh(0,0, 0,0, max_y-1, max_x-1)
        time.sleep(0.05)

if __name__ == "__main__":
    curses.wrapper(main)
