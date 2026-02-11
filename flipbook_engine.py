from tkinter import *
from tkinter import filedialog
from tkinter import colorchooser
from PIL import ImageGrab
from PIL import Image, ImageTk


start_x, start_y = None, None
CANVAS = None
pen_colour = "black"
brush_size = 3
current_tool = "FreeHand"
shape_preview = None 
frames = []
current_index = -1
onion_id = None
FPS = 24
frame_delay= int(1000/FPS)
is_playing = False
play_index = 0
play_img_id = None

thumb_canvas = None
thumb_ref = []
thumb_id = []
thumb_w = 120
thumb_h = 80
thumb_pad = 10

highlight_rect = None
selected_frame_index = -1 






def new_canvas():
    global CANVAS
    canvas=Canvas(flip, background= "white", width= 1188, height= 840, relief= RIDGE, bd="2")
    canvas.pack(pady="5")
    CANVAS=canvas
    CANVAS.bind("<Button-1>", start_draw)
    CANVAS.bind("<B1-Motion>", draw)
    CANVAS.bind("<ButtonRelease-1>", stop_draw)
    update_canvas_state()

def delete_canvas():
    global CANVAS, frames, current_index, onion_id, is_playing, play_index

    
    is_playing = False
    play_index = 0


    if CANVAS:
        CANVAS.destroy()
        CANVAS = None

    
    frames.clear()
    index_label.config(text=f"Current no. of frames : {len(frames)}")
    current_index = -1
    onion_id = None

    thumb_canvas.delete("all")
    thumb_ref.clear()
    thumb_id.clear()

    update_editing_state()
    update_canvas_state()

def update_canvas_state():
    if CANVAS is None:
        new_canvas_button.config(state=NORMAL)
    else:
        new_canvas_button.config(state=DISABLED)


def set_current_frame(index):
    global current_index
    current_index = index
    show_frame(index)
    update_editing_state()


def new_frame():
     
     global frames, current_index, onion_id

     if onion_id is not None:
          CANVAS.delete(onion_id)
          onion_id = None

     x = CANVAS.winfo_rootx()
     y = CANVAS.winfo_rooty()
     w = CANVAS.winfo_width()
     h = CANVAS.winfo_height()

     frame = ImageGrab.grab(bbox=(x, y, x+w, y+h))
     frames.append(frame)

     add_thumbnail(frame, len(frames)-1 )

     index_label.config(text=f"Current no. of frames : {len(frames)}")

     current_index+=1

     CANVAS.delete("all")

     if current_index >= 0 :
          prev_img = frames[current_index]

          onion_img = prev_img.copy()
          onion_img = onion_img.convert("RGBA")
          onion_img.putalpha(80)

          tk_onion = ImageTk.PhotoImage(onion_img)

          CANVAS.onion_ref = tk_onion

          onion_id = CANVAS.create_image(0,0, image=tk_onion, anchor="nw")

     new_frame_button.config(state=NORMAL)

     update_editing_state()

def del_frame():
    global frames, current_index, onion_id, is_playing

    if is_playing:
        return

    if not frames:
        return

    frames.pop()   # remove last frame

    # remove last thumbnail
    if thumb_id:
        tid = thumb_id.pop()
        thumb_canvas.delete(tid)
        thumb_ref.pop()

    current_index = len(frames) - 1

    index_label.config(text=f"Current no. of frames : {len(frames)}")

    CANVAS.delete("all")

    if frames:
        show_frame(current_index)
    else:
        current_index = -1


def animate():
     global is_playing, play_index, onion_id

     is_playing = False 

     if not frames:
       return
     
     if onion_id is not None:
          CANVAS.delete(onion_id)

     CANVAS.delete("all")

     is_playing = True
     play_index = 0

     play_next_frame()

def play_loop():
     global is_playing, play_index, onion_id

     is_playing = False

     if not frames:
       return
     
     if onion_id is not None:
          CANVAS.delete(onion_id)

     CANVAS.delete("all")

     is_playing = True
     play_index = 0

     loop()

def play_next_frame():
     global play_index, is_playing, play_img_id
     if not is_playing:
          return
     if play_index>= len(frames):
          stop_animation()
          return
     CANVAS.delete("all")
     
     frame = frames[play_index]

     tk_frame = ImageTk.PhotoImage(frame)

     CANVAS.play_ref = tk_frame

     play_img_id = CANVAS.create_image(0,0, image=tk_frame, anchor="nw")

     play_index += 1

     flip.after(frame_delay,play_next_frame)

def loop():
     global play_index, is_playing, play_img_id
     if not is_playing:
          return
     if play_index>= len(frames):
          play_index = 0
          
     CANVAS.delete("all")
     
     frame = frames[play_index]

     tk_frame = ImageTk.PhotoImage(frame)

     CANVAS.play_ref = tk_frame

     play_img_id = CANVAS.create_image(0,0, image=tk_frame, anchor="nw")

     play_index += 1

     flip.after(frame_delay,loop)

def stop_animation():
     global is_playing, play_index

     is_playing= False
     play_index=0

     if current_index>= 0:
          show_frame(current_index)



def show_frame(index):
    global CANVAS

    CANVAS.delete("all")

    frame = frames[index]
    tk_img = ImageTk.PhotoImage(frame)

    CANVAS.display_ref = tk_img   # prevent garbage collection
    CANVAS.create_image(0, 0, image=tk_img, anchor="nw")

    update_editing_state()

def next_frame():
    global current_index

    if current_index < len(frames) - 1:
        current_index += 1
        show_frame(current_index)

    update_editing_state()

def prev_frame():
    global current_index

    if current_index > 0:
        current_index -= 1
        show_frame(current_index)
    update_editing_state()

def reverse_animate():
     global is_playing, play_index, onion_id

     is_playing= False

     if not frames:
       return
     
     if onion_id is not None:
          CANVAS.delete(onion_id)

     CANVAS.delete("all")

     is_playing = True
     play_index = len(frames) - 1

     play_prev_frame()

def play_prev_frame():
     global play_index, is_playing, play_img_id
     if not is_playing:
          return
     if play_index < 0:
          stop_animation()
          return
     CANVAS.delete("all")
     
     frame = frames[play_index]

     tk_frame = ImageTk.PhotoImage(frame)

     CANVAS.play_ref = tk_frame

     play_img_id = CANVAS.create_image(0,0, image=tk_frame, anchor="nw")

     play_index -= 1

     flip.after(frame_delay,play_prev_frame)

def add_thumbnail(frame_img, index):
     global thumb_canvas, thumb_ref, thumb_id

     thumb = frame_img.copy()
     thumb.thumbnail((thumb_w,thumb_h))

     tk_thumb = ImageTk.PhotoImage(thumb)
     thumb_ref.append(tk_thumb)

     x = index* (thumb_w + thumb_pad) + thumb_pad
     y = thumb_h // 2 + 10

     tid = thumb_canvas.create_image(x, y, image= tk_thumb, anchor = "w")
     thumb_id.append(tid)

     thumb_canvas.tag_bind(tid, "<Button-1>", lambda e, idx=index: set_current_frame(idx))

     thumb_canvas.configure( scrollregion=thumb_canvas.bbox("all"))

def is_editable():
    return current_index == len(frames) - 1


def update_editing_state():
    state = NORMAL if is_editable() else DISABLED

    brush_button.config(state=state)
    eraser_button.config(state=state)
    Circle_button.config(state=state)
    rectangle_button.config(state=state)
    color_button.config(state=state)

def duplicate_frame():
    global CANVAS   
    
    new_frame()

    CANVAS.delete("all")

    frame = frames[-1]
    tk_img = ImageTk.PhotoImage(frame)

    CANVAS.display_ref = tk_img   # prevent garbage collection
    CANVAS.create_image(0, 0, image=tk_img, anchor="nw")

    update_editing_state()




def choose_colour():
    global pen_colour
    colour= colorchooser.askcolor(title="choose colour")
    if colour[1]:
        pen_colour= colour[1]

def set_tool(tool):
    global current_tool
    if not is_editable():
          return
    
    current_tool = tool     

def start_draw(event):
    global start_x, start_y
    start_x, start_y = event.x, event.y

def draw(event):
       global start_x, start_y, shape_preview

       if not is_editable():
          return

       if current_tool == "FreeHand":
              CANVAS.create_line(
                     start_x, start_y, event.x, event.y,
                     fill= pen_colour,
                     width= slider.get(),
                     capstyle=ROUND,
                     smooth= True,
                     tags= "drawn"
              )
              start_x, start_y = event.x, event.y


       elif current_tool == "Eraser":
              CANVAS.create_line(
                     start_x, start_y, event.x, event.y,
                     fill= "white",
                     width= slider.get(),
                     capstyle=ROUND,
                     smooth= True,
                     tags= "drawn"
                )
              start_x, start_y = event.x, event.y

                            
       elif current_tool in ("line", "Rectangle", "Circle"):
              if shape_preview :
                     CANVAS.delete(shape_preview)

              if current_tool == "line":
                     shape_preview = CANVAS.create_line(
                            start_x, start_y, event.x, event.y, 
                            fill=pen_colour,
                            width= slider.get(),
                            tags= "drawn"
                     )

              elif current_tool == "Rectangle":
                     shape_preview = CANVAS.create_rectangle(
                            start_x, start_y, event.x, event.y,
                            outline = pen_colour,
                            width= slider.get(),
                            tags= "drawn"
                     )
              elif current_tool == "Circle":
                     shape_preview = CANVAS.create_oval(
                            start_x, start_y, event.x, event.y,
                            outline = pen_colour,
                            width= slider.get(),
                            tags= "drawn"
                     )

def stop_draw(event):
       global shape_preview
       shape_preview = None



def export_gif():
    if is_playing:
         return
    
    if not frames:
        return

    file = filedialog.asksaveasfilename(
        defaultextension=".gif",
        filetypes=[("GIF files", "*.gif")]
    )
    if not file:
        return

    frames[0].save(
        file,
        save_all=True,
        append_images=frames[1:],
        duration=frame_delay,
        loop=0
    )

def export_pdf():
    if is_playing:
         return
    
    if not frames:
        return

    file = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF files", "*.pdf")]
    )
    if not file:
        return

    pdf_frames = [frame.convert("RGB") for frame in frames]

    pdf_frames[0].save(
        file,
        save_all=True,
        append_images=pdf_frames[1:]
    )

def set_fps(event=None):
    global FPS, frame_delay
    try:
        fps = int(fps_entry.get())
        if fps <= 0:
            return
        FPS = fps
        frame_delay = int(1000 / FPS)
    except ValueError:
        pass


if __name__ == '__main__':
    flip =Tk()
    
    flip.bind_all("<space>", lambda e: next_frame())


    flip.geometry("1600x900")
    flip.minsize(480,320)
    flip.maxsize(1920,1080)

    flip.title("FLIPBOOK_ANIMATOR")
    flip.config(bg = "gray11")
    
    index_label = Label(text = f"Current no. of total frames : {len(frames)}", bg="gray11", font= ("Helvetica", 16), foreground="DarkOrange2")
    index_label.pack(pady="5")

    flip.attributes("-fullscreen",True)
    flip.bind("<Escape>", lambda e: flip.attributes("-fullscreen", False))

    left_frame = Frame(flip, relief="flat", borderwidth=0, highlightthickness=0, bg="gray11")
    left_frame.pack(side=LEFT)

    slider = Scale(left_frame, from_= 1, to= 25, orient= VERTICAL, length = 200, width = 20, bg="gray17", fg="DarkOrange1", troughcolor="gray15",activebackground="DarkOrange1", highlightthickness=0, bd=0)
    slider.pack(side=TOP, fill="x", padx=90)
    
    fps_label = Label(left_frame, text="FPS", bg="gray11", fg="DarkOrange1")
    fps_label.pack(pady=(15, 0))

    fps_entry = Entry(left_frame,width=6,justify="center",bg="gray17",fg="DarkOrange1",insertbackground="DarkOrange1",relief=FLAT)
    fps_entry.insert(0, str(FPS))  # default 24
    fps_entry.pack(pady=5)


    new_canvas_button = Button(left_frame,text="New Canvas", command= new_canvas, background ="gray17",foreground= "DarkOrange1" ,relief= FLAT, activebackground="gray20", activeforeground="DarkOrange2" )
    delete_canvaS_button = Button(left_frame,text="Delete Canvas", command= delete_canvas, background ="gray17",foreground= "DarkOrange1" ,relief= FLAT,  activebackground="gray20", activeforeground="DarkOrange2" )
    new_frame_button = Button(left_frame,text="New Frame",command=new_frame, background ="gray17",foreground= "DarkOrange1" ,relief= FLAT,  activebackground="gray20", activeforeground="DarkOrange2" )
    duplicate_frame_button = Button(left_frame,text="Duplicate",command=duplicate_frame, background ="gray17",foreground= "DarkOrange1" ,relief= FLAT,  activebackground="gray20", activeforeground="DarkOrange2" )
    delete_frame_button = Button(left_frame,text="Delete",command=del_frame, background ="gray17",foreground= "DarkOrange1" ,relief= FLAT,  activebackground="gray20", activeforeground="DarkOrange2" )
    next_frame_button = Button(left_frame,text="Next Frame",command= next_frame, background ="gray17",foreground= "DarkOrange1" ,relief= FLAT, activebackground="gray20", activeforeground="DarkOrange2" )
    prev_frame_button = Button(left_frame,text="prev Frame",command=prev_frame, background ="gray17",foreground= "DarkOrange1" ,relief= FLAT,  activebackground="gray20", activeforeground="DarkOrange2" )
    animate_button = Button(left_frame,text="animate", command=animate ,background ="gray17",foreground= "DarkOrange1" ,relief= FLAT, activebackground="gray20", activeforeground="DarkOrange2" )
    reverse_animate_button = Button(left_frame,text="reverse", command= reverse_animate ,background ="gray17",foreground= "DarkOrange1" ,relief= FLAT, activebackground="gray20", activeforeground="DarkOrange2" )
    loop_button = Button(left_frame,text="loop", command=play_loop  ,background ="gray17",foreground= "DarkOrange1" ,relief= FLAT, activebackground="gray20", activeforeground="DarkOrange2" )
    stop_loop_button = Button(left_frame,text="stop", command= stop_animation  ,background ="gray17",foreground= "DarkOrange1" ,relief= FLAT, activebackground="gray20", activeforeground="DarkOrange2" )
    export_pdf_button = Button(left_frame,text="export pdf",command=export_pdf, background ="gray17",foreground= "DarkOrange1" ,relief= FLAT, activebackground="gray20", activeforeground="DarkOrange2" )
    export_gif_button = Button(left_frame,text="export gif",command=export_gif, background ="gray17",foreground= "DarkOrange1" ,relief= FLAT, activebackground="gray20", activeforeground="DarkOrange2" )
    

    for btn in (new_canvas_button, delete_canvaS_button, new_frame_button,duplicate_frame_button,delete_frame_button, next_frame_button,prev_frame_button,animate_button, reverse_animate_button,loop_button,stop_loop_button,export_pdf_button,export_gif_button):
       btn.pack(fill="x", padx=90, pady=0)



    right_frame = Frame(flip, relief="flat", borderwidth=0, highlightthickness=0, bg="gray11")
    right_frame.pack(side=RIGHT)
    brush_button = Button(right_frame,text="Brush", command=lambda:set_tool("FreeHand"), background ="gray17",foreground= "DarkOrange1" ,relief= FLAT,  activebackground="gray20", activeforeground="DarkOrange2" )
    color_button = Button(right_frame,text="Colour",command=choose_colour, background ="gray17",foreground= "DarkOrange1" ,relief= FLAT, activebackground="gray20", activeforeground="DarkOrange2" )
    eraser_button = Button(right_frame,text="Eraser",command=lambda:set_tool("Eraser"), background ="gray17",foreground= "DarkOrange1" ,relief= FLAT, activebackground="gray20", activeforeground="DarkOrange2" )
    Circle_button = Button(right_frame,text="Circle", command=lambda:set_tool("Circle"), background ="gray17",foreground= "DarkOrange1" ,relief= FLAT,  activebackground="gray20", activeforeground="DarkOrange2" )
    rectangle_button = Button(right_frame,text="Rectangle",command=lambda:set_tool("Rectangle"), background ="gray17",foreground= "DarkOrange1" ,relief= FLAT, activebackground="gray20", activeforeground="DarkOrange2" )
    
    for btn in (brush_button,color_button,eraser_button,Circle_button,rectangle_button):
        btn.pack(fill="x", padx=90, pady=5)


    timeline_frame = Frame(flip, bg="gray11", height= 120)
    timeline_frame.pack(side=BOTTOM, fill="x")

    thumb_canvas= Canvas(timeline_frame, height= 110, bg="gray17", highlightthickness=0)
    thumb_canvas.pack(side=TOP, fill="x", expand=True)

    thumb_scroll = Scrollbar(timeline_frame, orient= HORIZONTAL, command= thumb_canvas.xview)
    thumb_scroll.pack(side = BOTTOM, fill= "x")

    thumb_canvas.configure(xscrollcommand=thumb_scroll.set) 






    flip.mainloop()

