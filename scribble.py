from tkinter import*
from tkinter import filedialog
from tkinter import colorchooser
from tkinter import messagebox
from PIL import ImageGrab
from PIL import Image, ImageTk 

GI = None 
GW = None
GH = None
CANVAS = None
pen_colour = "black"
brush_size = 3
current_tool = "FreeHand"
start_x,start_y = None, None
shape_preview = None


def file():
        global GI
        global GW
        global GH
        max_width = 1280 
        max_height = 720
        filepath = filedialog.askopenfilename()
        img1 = Image.open(filepath)
        img_width,img_height=img1.size
        scale = min(max_width / img_width, max_height/img_height, 1)
        new_w = int(img_width * scale)
        new_h = int(img_height * scale)
        img1 = img1.resize((new_w, new_h))
        GI = ImageTk.PhotoImage(img1)
        GW = new_w
        GH = new_h

def openfile():
        file()
        global CANVAS
        canvas = Canvas(scribble, background="black", width= GW, height=GH, relief= "ridge", bd="2")
        canvas.pack()  
        canvas.create_image(0, 0, image = GI, anchor = NW, tags="background") 
        CANVAS = canvas
        CANVAS.bind("<Button-1>", start_draw) 
        CANVAS.bind("<B1-Motion>", draw)
        CANVAS.bind("<ButtonRelease-1>", stop_draw)



def changefile():
       CANVAS.delete("all")
       file()
       CANVAS.config(width=GW, height=GH)
       CANVAS.create_image(0, 0, image=GI, anchor=NW, tags="background")

def choose_color():
       global pen_colour
       color = colorchooser.askcolor(title= "choose color")
       if color[1]:
              pen_colour = color[1]

def set_tool(tool):
       global current_tool
       current_tool = tool 

def start_draw(event):
       global start_x, start_y
       start_x,start_y = event.x, event.y

def draw(event):
       global start_x, start_y, shape_preview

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
              r = slider.get()
              items = CANVAS.find_overlapping(
                     event.x - r, event.y - r,
                     event.x + r, event.y + r
              )
              for item in items :
                     if "drawn" in CANVAS.gettags(item):
                            CANVAS.delete(item)

                            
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


def save_canvas():
       try:
              scribble.update_idletasks()
              scribble.update()

              scale = 1.25

              x = int(CANVAS.winfo_rootx()*scale)
              y = int(CANVAS.winfo_rooty()*scale)
              x1= int((CANVAS.winfo_rootx() + CANVAS.winfo_width())*scale)
              y1= int((CANVAS.winfo_rooty() + CANVAS.winfo_height())*scale)

              file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files","*.png")])

              if file_path:
                     ImageGrab.grab().crop((x,y,x1,y1)).save(file_path)
                     messagebox.showinfo("save successful", f"Canvas saved as {file_path}")
       except Exception as e:
              messagebox.showerror("save error", str(e))

if __name__ == '__main__':
    scribble= Tk()

    scribble.geometry("1350x800")
    scribble.minsize(480,320)      
    scribble.maxsize(1920,1080)
    scribble.title("SCRIBBLE")
    scribble.config(background="#5e0202")
    welcome_label=Label(text = "WELCOME TO SCRIBBLE \n SELECT AN IMAGE AND SCRIBBLE AWAY!", bg = "#5e0202", font ="Chaucer, 16", foreground = "white")
    welcome_label.pack()
    
    

    select_button = Button(scribble, text = "select an image", padx = '4', pady='2', command= openfile)   
    select_button.place(relx=0.05, rely = 0.95, anchor = CENTER)

    change_button = Button(scribble, text = "change the image", padx = '4', pady='2', command = changefile )
    change_button.place(relx=0.05, rely = 0.85, anchor = CENTER)

    toolbar = Frame(scribble, bg = "#5e0202")
    toolbar.pack(side="right", fill="y", padx=5)

    color_button = Button(toolbar, text = "🎨Color", command = choose_color, bg="silver", fg="black", width= "15")
    color_button.pack(padx="5")
    free_button = Button(toolbar, text = "🖌️FreeHand", command=lambda:set_tool("FreeHand"), bg="silver", fg="black", width= "15")
    free_button.pack(padx="5")
    eraser_button = Button(toolbar, text = "🧼Eraser", command=lambda:set_tool("Eraser"), bg="silver", fg="black", width= "15")
    eraser_button.pack(padx="5")
    line_button = Button(toolbar, text = "📏line", command=lambda:set_tool("line"), bg="silver", fg="black", width= "15")
    line_button.pack(padx="5")
    rectangle_button = Button(toolbar, text = "🌫️Rectangle", command=lambda:set_tool("Rectangle"), bg="silver", fg="black", width= "15")
    rectangle_button.pack(padx="5")
    circle_button = Button(toolbar, text = "⚫Circle", command=lambda:set_tool("Circle"), bg="silver", fg="black", width= "15")
    circle_button.pack(padx="5")
    save_button = Button(toolbar, text = "💾Save",command= save_canvas, bg="silver", fg="black", width= "15")
    save_button.pack(padx="5")
    

    size_frame = Frame(scribble, bg = "#5e0202")
    size_frame.pack(side="left", pady = "5")
    slider_label=Label(size_frame, text="Brush\nSize", bg="silver", fg="black")
    slider_label.pack(padx="5")
    slider=Scale(size_frame,from_= 1, to= 20, orient="vertical",length=200)
    slider.set(5)
    slider.pack(side="left",padx=20)
    
    scribble.mainloop()
       
