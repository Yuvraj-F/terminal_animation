import os
import time

# \x1b[{height}A\r this can jump across \n to go to height line above 
# \x1b[{height}B The letter at the end is the direction so B goes height lines below current line

class Window:
    def __init__(self, fps=30, frame_generator=None):
        self.width, self.height = os.get_terminal_size()
        
        self.fps=fps
        self.frame_generator = frame_generator
        self.regenerate_frames()
        self.curr_frame_idx = 0

        self.frame_time_ms = (1/fps) * 1000
        self.last_frame_time = time.time()
        self.logfile = open("logs.txt", "w")

    def check_terminal_resized(self):
        term_size = os.get_terminal_size()
        if (self.width, self.height) != term_size:
            self.width, self.height = term_size
            return True
        else:
            return False
    
    def clear_terminal(self):
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def set_frame_generator(self, callback):
        self.frame_generator=callback

    def regenerate_frames(self):
        self.frames = self.frame_generator(self.width, self.height, self.fps)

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
        window = Window(fps=60, frame_generator=create_animation)
        window.loop()
    except KeyboardInterrupt:
        print("\nExiting...")
