import os
import time

# \x1b[{height}A\r this can jump across \n to go to height line above 
# \x1b[{height}B The letter at the end is the direction so B goes height lines below current line
        
class Pixel:
    def __init__(self, x, y, char="·"):
        self.char = char
        self.x = x 
        self.y = y

class Frame:
    def __init__(self, x=0, y=0):
        self.x_offset = x
        self.y_offset = y
        self.lines = []

    def add_line(self, line):
        for pixel in line:
            pixel.x = pixel.x + self.x_offset
            pixel.y = pixel.y + self.y_offset
        self.lines.append(line)

class Animation:
    def __init__(self, frames):
        self.frames = frames
        self.i = -1

    def next(self):
        self.i = (self.i + 1) % len(self.frames) 
        return self.frames[self.i]

    def bake(self):
        frames = []
        for frame in self.frames:
            for line in frame.lines:
                for pixel in line:
                    frames.append(pixel)
        return frames

class Window:
    def __init__(self, fill="·", fps=30, frames=None, animation=None):
        self.fill = fill
        self.width, self.height = os.get_terminal_size()
        
        self.frames = frames
        self.curr_frame_idx = 0

        self.fps=fps
        self.frame_time_ms = (1/fps) * 1000
        self.last_frame_time = time.time()
        self.logfile = open("logs.txt", "w")
        self.animation = animation
        self._resize_window()

    def check_terminal_resized(self):
        term_size = os.get_terminal_size()
        if (self.width, self.height) != term_size:
            self.width, self.height = term_size
            self._resize_window()
            return True
        else:
            return False
    
    def clear_terminal(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def _resize_window(self):
        rows = []
        for _ in range(self.height):
            rows.append(self.fill * self.width)
        self.window = rows
    
    def set_animation(self, a):
        self.animation = a

    def set_frames(self, frames):
        self.frames = frames
        self.curr_frame_idx = 0
    
    def set_frame_generator(self, callback):
        self.frame_generator=callback

    def regenerate_frames(self):
        self.frames = self.frame_generator(self.width, self.height, self.fps)
    
    def place_pixel(self, pixel: Pixel):
        if pixel.y <= self.height and pixel.x <= self.width:
            row = ""
            for i, c in enumerate(self.window[pixel.y]):
                if i == pixel.x:
                    row += pixel.char
                else:
                    row += c
            self.window[pixel.y] = row

    def place_frame(self, frame):
        for line in frame:
            for pixel in line:
                self.place_pixel(pixel)

    def render_frame(self):
        last_pixel_i = self.curr_frame + self.frame_w * self.frame_h
        for pixel in self.frames[self.curr_frame:last_pixel_i]:
            self.place_pixel(pixel)
        self.curr_frame = last_pixel_i % len(self.frames)

    def draw_next_frame(self):
        self.check_terminal_resized()
        self.render_frame()

    def delta_time_ms(self):
        return (time.time()-self.last_frame_time)*1000

    def show(self):
        self.clear_terminal()
        print("\n".join(self.window), end="", flush=True)

    def log(self, msg):
        self.logfile.write(msg+"\n")

    def sleep(self):
        delta = self.delta_time_ms()
        sleep_time = (self.frame_time_ms - delta) / 1000
        self.log(f"Delta: {delta}ms | Frame time {self.frame_time_ms}ms. Sleeping for {sleep_time*1001}ms")
        if delta < self.frame_time_ms:
            time.sleep(sleep_time)
        self.last_frame_time = time.time()

    def loop(self):
        clear_command = "\x1b[H\x1b[J"
        self.regenerate_frames()
        total_frames = len(self.frames) 
        while True:
            current_frame_string = self.frames[self.curr_frame_idx]
            print(f"{clear_command}{current_frame_string}", end="", flush=True)
            self.curr_frame_idx = (self.curr_frame_idx + 1) % total_frames
            
            if self.check_terminal_resized():
                self.regenerate_frames()

            # 2. FRAME TIMING CONTROL
            delta = (time.time() - self.last_frame_time) * 1000
            sleep_time = (self.frame_time_ms - delta) / 1000
            
            self.logfile.write(f"Delta: {delta:.2f}ms | Sleeping for: {max(0.0, sleep_time*1000):.2f}ms\n")
            
            if delta < self.frame_time_ms:
                time.sleep(sleep_time)
                
            self.last_frame_time = time.time()

            #self.draw_next_frame()
            #self.show()
            #self.sleep()
    
def diagonal_ascii_sweep(w, h, fps):
    frames = []
    frame_width = w/fps
    for i in range(fps+1):
        frame = Frame(w//2, h//2)
        for y in range(h):
            line = []
            for x in range(w):
                line.append(Pixel(x, y, chr(33 + int((y + x + i*frame_width) % 94))))
            frame.add_line(line)
        frames.append(frame)

    return Animation(frames).bake(), w, h

def create_animation(w, h, fps):
    frames = []
    sweep_speed = 0.5
    stride = 1 #coprime of 94 so it loops through all characters
    for i in range(int(94/sweep_speed) +1):
        frame = Frame(w//2, h//2)
        for y in range(h):
            line = []
            for x in range(w):
                line.append(Pixel(x, y, chr(33 + int(((y + x + i*sweep_speed)*stride) % 94))))
            frame.add_line(line)
        frames.append(frame)

    return Animation(frames).bake(), w, h

def create_animation(w, h, fps):
    baked_frames = []
    sweep_speed = 1
    stride = 1
    
    total_frames = 94 // sweep_speed
    hold_frames = max(fps // total_frames, 1)
    
    for i in range(total_frames+1):
        lines = []
        for y in range(h):
            row_chars = []
            for x in range(w):
                char_idx = int(((y + x + i * sweep_speed) * stride) % 94)
                row_chars.append(chr(33 + char_idx))
            
            # Combine characters into a solid row string
            lines.append("".join(row_chars))
        
        # Join all rows with newlines to form a complete 2D text canvas frame
        frame_string = "\n".join(lines)
        for _ in range(hold_frames):
            baked_frames.append(frame_string)

    return baked_frames

if __name__ == "__main__":
    try:
        fps = 60
        window = Window(fill=" ", fps=fps)
        frames = create_animation(window.width//2, window.height//2, fps)
        #window.set_frames(frames)
        window.set_frame_generator(create_animation)
        window.loop()
    except KeyboardInterrupt:
        print("\nExiting...")
