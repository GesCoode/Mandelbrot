import tkinter
import sys
from tkinter import Toplevel, Text, Button, END, filedialog, messagebox
from PIL import ImageGrab, ImageTk

# Set recursion depth
sys.setrecursionlimit(6000)


"""

GlOBAL VARIABLES
v
"""

# Variables
GridSize = 400
MaxIterations = 100
Zoom = 2
ScrollSpeed = 2  # Between 1.1 and 10
xshift = -200
yshift = 0
Quality = 16
JConstant = -0.72
JImaginary = 0.25

MouseIsPressed = False
CrossVis = True
MainRunning = False
Julia = False
SlowApproach = True

ScrollTimeOut = None
BracketZoomTimeout = None
KeyMovingTimeOut = None
MouseMoveTimeOut = None

"""

COLOR PROFILES
v
"""

color_libraryAll = [
    '#FF0000',
    '#FF7F00',
    '#FFFF00',
    '#7FFF00',
    '#00FF00',
    '#00FF7F',
    '#00FFFF',
    '#007FFF',
    '#0000FF',
    '#7F00FF',
    '#FF00FF',
    '#FF007F'
]  # Standard hippy colors

color_libraryMatrix = [
    '#001F00',
    '#003300',
    '#004C00',
    '#006600',
    '#008000',
    '#009900',
    '#00B200',
    '#00CC00',
    '#00E600',
    '#00FF00',
    '#33FF33',
    '#66FF66'
]  # Matrix

color_libraryIce = [
    '#E0F7FA',
    '#B2EBF2',
    '#81D4FA',
    '#4FC3F7',
    '#29B6F6',
    '#03A9F4',
    '#0288D1',
    '#01579B',
    '#80DEEA',
    '#00BCD4',
    '#26C6DA',
    '#00ACC1',
    '#E1F5FE',
    '#B3E5FC',
    '#90CAF9',
    '#64B5F6',
    '#42A5F5',
    '#FFFFFF',
    '#BBDEFB',
    '#B0BEC5',
    '#CFD8DC',
    '#8ECAE6',
    '#219EBC',
    '#023047',
    '#ADFAFF',
    '#89CFF0',
    '#5DADE2',
    '#2E86C1',
    '#154360',
    '#D1F2EB',
    '#76D7C4',
    '#A3E4D7',
    '#AEDFF7',
    '#74BBFB',
    '#DDEFFF',
    '#D1F1FF',
    '#AFEEEE',
    '#88D0FF',
    '#B9F2FF',
    '#DAF7F7',
    '#B0C4DE',
    '#D8F3DC',
    '#C3FDB8',
    '#7FDBFF'
]  # Ice

color_libraryFire = [
    '#FF4500',
    '#FF6347',
    '#FF8C00',
    '#FFA500',
    '#FFD700',
    '#FF5733',
    '#C70039',
    '#B22222',
    '#DC143C',
    '#8B0000',
    '#FF2400',
    '#D2691E',
    '#A52A2A',
    '#E74C3C',
    '#FB8C00'
]  # Fire

color_libraryZebraPastel = [
    '#FFB3BA',
    '#000000',
    '#FFC1A1',
    '#000000',
    '#FFD1C1',
    '#000000',
    '#FFE3B3',
    '#000000',
    '#FFFACD',
    '#000000',
    '#D4EDB2',
    '#000000',
    '#BAFFC9',
    '#000000',
    '#B4F8E1',
    '#000000',
    '#BAE1FF',
    '#000000',
    '#C8C7FF',
    '#000000',
    '#D4BAFF',
    '#000000',
    '#FFB3E1',
    '#000000'
]  # Black and pastel colors

color_libraryBlackWhite = [
    '#FFFFFF',
    '#000000'
]  # Black and white

color_librarySmooth = [
    '#FFFFFF',
    '#000001'
]  # Black and white used for LowQuality

# Starting color profile
MainProfile = color_libraryIce


"""

I/O Functions
v
"""

# Conditional functions for user experience
def CollectMoving():
    global KeyMovingTimeOut
    if KeyMovingTimeOut is not None:
        root.after_cancel(KeyMovingTimeOut)
        LowQuality()
    KeyMovingTimeOut = root.after(600 * SlowApproach, KeyMovingStopped)

# These functions are used to block input from the user when Main is running
def BracketZoomStopped():
    if MainRunning == False:
        Main()


def ScrollingStopped():
    if MainRunning == False:
        Main()


def MouseMoveStopped():
    if MainRunning == False:
        Main()

# Test to see if the mouse is moving
def MouseIsMoving():
    global MouseMoveTimeOut
    if MouseMoveTimeOut is not None:
        root.after_cancel(MouseMoveTimeOut)
    MouseMoveTimeOut = root.after(100 + 700 * SlowApproach, MouseMoveStopped)


# Here the Input keys are defined. root.after Functions are timed. When the timer runs out, it'll execute the Main image function
def RightBracketKey(null):
    global Zoom, xshift, yshift, BracketZoomTimeout
    if MainRunning == False:
        Zoom /= ScrollSpeed
        LowQuality()
        if BracketZoomTimeout is not None:
            root.after_cancel(BracketZoomTimeout)
        BracketZoomTimeout = root.after(700 * SlowApproach, BracketZoomStopped)


def LeftBracketKey(null):
    global Zoom, xshift, yshift, BracketZoomTimeout
    if MainRunning == False:
        Zoom *= ScrollSpeed
        LowQuality()
        if BracketZoomTimeout is not None:
            root.after_cancel(BracketZoomTimeout)
        BracketZoomTimeout = root.after(700 * SlowApproach, BracketZoomStopped)


def JuliaKey(null):
    if MainRunning == False:
        ActivateJulia()


def EnterKey(null):
    if MainRunning == False:
        Reinitialize()


def EscKey(null):
    ExitProgram()


def KeyMovingStopped():
    if MainRunning == False:
        Main()


def AKey(null):
    global xshift
    if MainRunning == False:
        xshift -= 1 * Zoom
        UpdateVariablesDisplay()
        CollectMoving()


def DKey(null):
    global xshift
    if MainRunning == False:
        xshift += 1 * Zoom
        UpdateVariablesDisplay()
        CollectMoving()


def WKey(null):
    global yshift
    if MainRunning == False:
        yshift -= 1 * Zoom
        UpdateVariablesDisplay()
        CollectMoving()


def SKey(null):
    global yshift
    if MainRunning == False:
        yshift += 1 * Zoom
        UpdateVariablesDisplay()
        CollectMoving()


# An input with consistent value changes
def Scroll(event):
    global Zoom, xshift, yshift, ScrollTimeOut
    if MainRunning == False:
        if event.delta > 0:  # Scroll Up
            Zoom *= ScrollSpeed
            LowQuality()

        elif event.delta < 0:  # Scroll Down
            Zoom /= ScrollSpeed
            LowQuality()

    if ScrollTimeOut is not None:
        root.after_cancel(ScrollTimeOut)
    ScrollTimeOut = root.after(500 * SlowApproach, ScrollingStopped)

# Mouse input for navigation
def MousePress(event): #Mouse is pressed
    MouseIsMoving()
    if MainRunning == False:
        global MouseIsPressed, newx, newy
        MouseIsPressed = True
        LowQuality()
        newx = event.x
        newy = event.y


def MouseMove(event): #Mouse is moving
    global newx, newy, xshift, yshift
    MouseIsMoving()
    if MouseIsPressed and MainRunning == False:
        DeltaMoveX = newx - event.x
        DeltaMoveY = newy - event.y
        xshift += DeltaMoveX * Zoom
        yshift += DeltaMoveY * Zoom
        newx = event.x
        newy = event.y
        LowQuality()


def MouseRelease(null): #Mouse is released
    global MouseMoveTimeOut
    MouseIsMoving()
    if MainRunning == False:
        global MouseIsPressed
        MouseIsPressed = False


"""

MAIN FUNCTIONS
v
"""

# Returns the Mandel- or Julia number. It is faster to put these functions separate, but oh well.
def mandel_getal(x, y):
    global Julia, JConstant, JImaginary
    if Julia:
        xtemp = x
        ytemp = y
        JuliaVal = 0

        while (xtemp * xtemp + ytemp * ytemp) < 4 and JuliaVal < MaxIterations:
            aj = xtemp * xtemp - ytemp * ytemp + JConstant
            bj = 2 * xtemp * ytemp + JImaginary
            xtemp = aj
            ytemp = bj

            JuliaVal += 1

        return JuliaVal if JuliaVal < MaxIterations else None

    else:
        a, b, a2, b2 = 0, 0, 0, 0
        MandelVal = 0

        while a2 + b2 <= 4 and MandelVal < MaxIterations:
            b = 2 * a * b + y
            a = a2 - b2 + x
            a2 = a * a
            b2 = b * b
            MandelVal += 1

        return MandelVal if MandelVal < MaxIterations else None


# Renders low quality image useful for realtime navigation
def LowQuality():
    global xshift, yshift, Zoom, CrossVis, GridSize, Quality
    NewGrid = GridSize // Quality
    MainCanvas.delete("all")

    A = (Quality * Zoom) / GridSize
    Bx = ((NewGrid // 2) * Quality * Zoom - xshift) / GridSize
    By = ((NewGrid // 2) * Quality * Zoom - yshift) / GridSize

    for x in range(0, NewGrid + 1):
        xclamp = A * x - Bx
        for y in range(0, NewGrid + 1):
            yclamp = A * y - By
            Out = mandel_getal(xclamp, yclamp)
            if Out == None:
                MainCanvas.create_rectangle((x * Quality, y * Quality), (x * Quality + Quality, y * Quality + Quality),
                                            fill="Black", outline="")
            else:
                ColorIndex = Out % len(MainProfile)
                HexColor = MainProfile[ColorIndex]
                MainCanvas.create_rectangle((x * Quality, y * Quality), (x * Quality + Quality, y * Quality + Quality),
                                            fill=HexColor, outline="")

    if CrossVis == True:
        MainCanvas.create_line(GridSize // 2 - 5, GridSize // 2, GridSize // 2 + 6, GridSize // 2, fill="White")
        MainCanvas.create_line(GridSize // 2, GridSize // 2 - 5, GridSize // 2, GridSize // 2 + 6, fill="White")

    UpdateVariablesDisplay()
    root.update()


# This function returns a Hex value necessary to create the gradient colors
def RGBToHex(rgb):
    return f'#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}'


# Main function. Rather slow due to python being interpreted and no Threading is not faster and TKinter doesn't allow Multiprocessing. This is why we have the LowQuality function
def Main():
    global MainRunning, MouseIsPressed
    if not MainRunning:
        MainRunning = True
        img = tkinter.PhotoImage(width=GridSize, height=GridSize)
        Progress = 0
        Add = 100 / GridSize

        A = Zoom / GridSize
        Bx = ((GridSize // 2) * Zoom - xshift) / GridSize
        By = ((GridSize // 2) * Zoom - yshift) / GridSize

        for x in range(GridSize):
            Progress += Add
            loadscreen(Progress)
            xclamp = A * x - Bx

            for y in range(GridSize):
                yclamp = A * y - By
                Out = mandel_getal(xclamp, yclamp)
                if MainProfile != color_librarySmooth:
                    if Out is None:
                        color = "#000000"
                        img.put(color, (x, y))
                    else:
                        ColorIndex = Out % len(MainProfile)
                        color = MainProfile[ColorIndex]
                        img.put(color, (x, y))
                else:
                    if Out is None:
                        color = (0, 0, 0)
                        img.put(RGBToHex(color), (x, y))
                    else:
                        red_value = int((1 - (x / (GridSize - 1))) * 255)
                        blue_value = int((y / (GridSize - 1)) * 255)
                        color = (red_value, 0, blue_value)
                        img.put(RGBToHex(color), (x, y))

        if CrossVis:
            MidX = GridSize // 2
            MidY = GridSize // 2

            for x in range(MidX - 5, MidX + 6):
                img.put("white", (x, MidY))

            for y in range(MidY - 5, MidY + 6):
                img.put("white", (MidX, y))

        MainCanvas.delete("all")
        MainCanvas.create_image((0, 0), image=img, anchor=tkinter.NW)
        MainCanvas.img = img

        UpdateVariablesDisplay()

        root.update()
        MainRunning = False


"""

GUI FUNCTIONS
v
"""

# Functions to tell the code what to do when the GUI parses an input.
def ExitProgram():
    root.quit()


def MakeScreenShot():
    if CrossVis == True:
        ShowCross()
        TakeScreenshot()
        ShowCross()
    else:
        Main()
        TakeScreenshot()


def AdjustGridSize(val): #Adjusts the image size
    if MainRunning == False:
        global GridSize, MainCanvas
        GridSize = val
        LoadCanvas.configure(width=GridSize)
        MainCanvas.configure(width=GridSize, height=GridSize)
        LowQuality()
        Main()


def ShowCross(): #Decides if the white crosshair in the middle of the screen should be displayed
    if MainRunning == False:
        global CrossVis
        if CrossVis == True:
            CrossVis = False
        else:
            CrossVis = True
        LowQuality()
        Main()


def AdjustScrollSpeed(val):
    global ScrollSpeed
    ScrollSpeed = val


def Reinitialize(): #Recalculates the image with the user inputs from the right frame
    global xshift, yshift, Zoom, MaxIterations
    try:
        xshift = float(PosXNum.get())
        yshift = float(PosYNum.get())
        Zoom = (1 / float(ZoomNum.get()))
        MaxIterations = int(IterationsNum.get())
        LowQuality()
        Main()

    except: #If an input is not valid, this fires. I let it go to an error.
        pass


def QualitySlider(value):
    global Quality
    Quality = int(int(value) ** 1.5)
    LowQuality()


def on_slider_release(event=None): #Relaunches Main after adjusting the quality slider
    Main()


# Julia UX
def ActivateJulia(): # Decides if Julia or Mandelbrot should be displayed
    global Julia
    if Julia == False and MainRunning == False:
        Julia = True
        JuliaSliders()
        Reinitialize()
    elif MainRunning == False:
        JuliaSliderCNum.destroy()
        JuliaSliderINum.destroy()
        Julia = False
        Reinitialize()


def JuliaSliders(): #Adds the sliders for Julia
    global JuliaSliderCNum, JuliaSliderINum
    JuliaSliderCNum = tkinter.Scale(RightFrame, from_=-100, to=100, orient=tkinter.HORIZONTAL, label="Julia Constant",
                                    showvalue=False, command=JuliaC)
    JuliaSliderCNum.pack(pady=0, fill=tkinter.X)
    JuliaSliderCNum.set(-70)

    JuliaSliderINum = tkinter.Scale(RightFrame, from_=-100, to=100, orient=tkinter.HORIZONTAL, label="Julia Imaginary",
                                    showvalue=False, command=JuliaI)
    JuliaSliderINum.pack(pady=0, fill=tkinter.X)
    JuliaSliderINum.set(27)


def JuliaC(value):
    global JConstant
    JConstant = int(value) / 100
    LowQuality()


def JuliaI(value):
    global JImaginary
    JImaginary = int(value) / 100
    LowQuality()


# General UX
def UserFriendly(): #This decides if the program should be run fast or with user experience in mind
    global SlowApproach
    if SlowApproach == True:
        ConfirmKernel()
    else:
        SlowApproach = True

def ConfirmKernel(): #Launches the confirmation message for kernel mode
    global SlowApproach
    response = messagebox.askyesno("Confirmation",
                                   "Turning this off improves computing at the cost of user experience.\n\n"
                                   "Are you sure?")
    if response:
        SlowApproach = False


def UpdateVariablesDisplay(): #Update the values inside the parameter frame
    PosXNum.delete(0, tkinter.END)
    PosYNum.delete(0, tkinter.END)
    ZoomNum.delete(0, tkinter.END)
    IterationsNum.delete(0, tkinter.END)
    PosXNum.insert(0, str(xshift))
    PosYNum.insert(0, str(yshift))
    ZoomNum.insert(0, str((1 / Zoom)))
    IterationsNum.insert(0, str(MaxIterations))


# Screenshot functions
def TakeScreenshot(): #Main Screenshot function
    global root, MainCanvas
    x = int(root.winfo_rootx()) * 1.33333
    y = int(root.winfo_rooty()) * 1.33333
    width = int(MainCanvas.winfo_width())
    height = int(MainCanvas.winfo_height())
    shot = ImageGrab.grab(bbox=(int(x), int(y), int(x + width), int(y + height)))
    preview_popup(shot)


def preview_popup(img): #Screenshot preview popup
    preview_window = Toplevel()
    preview_window.title("Screenshot Preview")
    tk_img = ImageTk.PhotoImage(img)

    image_label = tkinter.Label(preview_window, image=tk_img)
    image_label.image = tk_img
    image_label.pack()

    save_button = tkinter.Button(preview_window, font="14", text="Save", command=lambda: save_image(img))
    save_button.pack(pady=0)


def save_image(img):
    file_path = filedialog.asksaveasfilename(defaultextension=".png",
                                             filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg;*.jpeg"),
                                                        ("All files", "*.*")])
    if file_path:
        img.save(file_path)


"""

COLOR PROFILES AND EXAMPLES
v
"""

# Parses the color profile when the user decides to switch between profiles
def ColorAll():
    if MainRunning == False:
        global MainProfile
        MainProfile = color_libraryAll
        LowQuality()
        Main()


def ColorMatrix():
    if MainRunning == False:
        global MainProfile
        MainProfile = color_libraryMatrix
        LowQuality()
        Main()


def ColorFire():
    if MainRunning == False:
        global MainProfile
        MainProfile = color_libraryFire
        LowQuality()
        Main()


def ColorIce():
    if MainRunning == False:
        global MainProfile
        MainProfile = color_libraryIce
        LowQuality()
        Main()


def ColorZebraPastel():
    if MainRunning == False:
        global MainProfile
        MainProfile = color_libraryZebraPastel
        LowQuality()
        Main()


def ColorBlackWhite():
    if MainRunning == False:
        global MainProfile
        MainProfile = color_libraryBlackWhite
        LowQuality()
        Main()


def ColorSmooth():
    if MainRunning == False:
        global MainProfile
        MainProfile = color_librarySmooth
        LowQuality()
        Main()


# Hard referenced example pictures
def MandelBasePic(x, y, zoom, iter): #Base parse for Mandel
    global PosXNum, PosYNum, IterationsNum, ZoomNum
    PosXNum.delete(0, tkinter.END)
    PosYNum.delete(0, tkinter.END)
    ZoomNum.delete(0, tkinter.END)
    IterationsNum.delete(0, tkinter.END)
    PosXNum.insert(0, x)
    PosYNum.insert(0, y)
    ZoomNum.insert(0, zoom)
    IterationsNum.insert(0, iter)
    Reinitialize()


def JuliaBasePic(x, y, zoom, iter, c, i): #Base parse for Julia which includes more variables
    global PosXNum, PosYNum, IterationsNum, ZoomNum, JuliaSliderCNum, JuliaSliderINum
    PosXNum.delete(0, tkinter.END)
    PosYNum.delete(0, tkinter.END)
    ZoomNum.delete(0, tkinter.END)
    IterationsNum.delete(0, tkinter.END)
    PosXNum.insert(0, x)
    PosYNum.insert(0, y)
    ZoomNum.insert(0, zoom)
    IterationsNum.insert(0, iter)
    JuliaSliderCNum.set(c)
    JuliaSliderINum.set(i)
    Reinitialize()


# Here are all the example pictures
def Picture1():
    global MainProfile
    if MainRunning == False and Julia == False:
        MainProfile = color_libraryZebraPastel
        x = -151.18030452730045
        y = 260.80965399767035
        zoom = 3283891.0
        iter = 140
        MandelBasePic(x, y, zoom, iter)
    elif MainRunning == False:
        MainProfile = color_libraryZebraPastel
        x = 132.25
        y = 28.5
        zoom = 4
        iter = 45
        c = -74
        i = 27
        JuliaBasePic(x, y, zoom, iter, c, i)


def Picture2():
    global MainProfile
    if MainRunning == False and Julia == False:
        MainProfile = color_libraryAll
        x = -91.02734375
        y = -294.4140625
        zoom = 256
        iter = 100
        MandelBasePic(x, y, zoom, iter)
    elif MainRunning == False:
        MainProfile = color_libraryFire
        x = 0
        y = 0
        zoom = 0.25
        iter = 200
        c = 0
        i = 0
        JuliaBasePic(x, y, zoom, iter, c, i)


def Picture3():
    global MainProfile
    if MainRunning == False and Julia == False:
        MainProfile = color_librarySmooth
        x = 156.8359375
        y = 147.203125
        zoom = 64.0
        iter = 70
        MandelBasePic(x, y, zoom, iter)
    elif MainRunning == False:
        MainProfile = color_libraryFire
        x = -229.390625
        y = -131.25
        zoom = 512
        iter = 70
        c = -85
        i = -21
        JuliaBasePic(x, y, zoom, iter, c, i)


def Picture4():
    global MainProfile
    if MainRunning == False and Julia == False:
        MainProfile = color_libraryFire
        x = -463.92138671875
        y = -110.921875
        zoom = 2048
        iter = 100
        MandelBasePic(x, y, zoom, iter)
    elif MainRunning == False:
        MainProfile = color_libraryIce
        x = 197.75
        y = -80.25
        zoom = 4
        iter = 100
        c = -70
        i = 41
        JuliaBasePic(x, y, zoom, iter, c, i)


def Picture5():
    global MainProfile
    if MainRunning == False and Julia == False:
        MainProfile = color_libraryBlackWhite
        x = -517.8371712714434
        y = 30.833983279764652
        zoom = 134217728.0
        iter = 150
        MandelBasePic(x, y, zoom, iter)
    elif MainRunning == False:
        MainProfile = color_librarySmooth
        x = -324
        y = -80
        zoom = 4
        iter = 100
        c = -70
        i = 27
        JuliaBasePic(x, y, zoom, iter, c, i)


def Picture6():
    global MainProfile
    if MainRunning == False and Julia == False:
        MainProfile = color_libraryZebraPastel
        x = -517.8406982421875
        y = 30.843032836914062
        zoom = 65536.0
        iter = 125
        MandelBasePic(x, y, zoom, iter)
    elif MainRunning == False:
        MainProfile = color_libraryFire
        x = -31.5
        y = -1
        zoom = 0.5
        iter = 100
        c = -79
        i = 27
        JuliaBasePic(x, y, zoom, iter, c, i)


def Picture7():
    global MainProfile
    if MainRunning == False and Julia == False:
        MainProfile = color_libraryAll
        x = 171.859375
        y = 136.375
        zoom = 64.0
        iter = 60
        MandelBasePic(x, y, zoom, iter)
    elif MainRunning == False:
        MainProfile = color_libraryMatrix
        x = -225
        y = -35
        zoom = 0.5
        iter = 100
        c = -68
        i = 0
        JuliaBasePic(x, y, zoom, iter, c, i)


def Picture8():
    global MainProfile
    if MainRunning == False and Julia == False:
        MainProfile = color_libraryIce
        x = -371.5550537109375
        y = -124.7686767578125
        zoom = 128.0
        iter = 100
        MandelBasePic(x, y, zoom, iter)
    elif MainRunning == False:
        MainProfile = color_libraryZebraPastel
        x = -158.75
        y = -129.75
        zoom = 4
        iter = 150
        c = -53
        i = -56
        JuliaBasePic(x, y, zoom, iter, c, i)


"""

POP-UPS
v
"""

# Pop-ups from Credits, Shortcuts and Info buttons
def Credits():
    CreditsPopUp = Toplevel(root)
    CreditsPopUp.title("Credits")
    CreditsPopUp.geometry("400x100")

    text = Text(CreditsPopUp, wrap=tkinter.WORD)
    text.insert(END, "Made by:\n"
                     "Jeroen Versteegh and Rolf Spijkervet")
    text.pack(pady=10, padx=10, fill=tkinter.BOTH, expand=False)
    text.config(state=tkinter.DISABLED)
    ok_button = Button(CreditsPopUp, text="Understood", command=CreditsPopUp.destroy)
    ok_button.pack()


def Commands():
    CommandsPopUp = Toplevel(root)
    CommandsPopUp.title("Useful shortcuts")
    CommandsPopUp.geometry("800x450")

    text = Text(CommandsPopUp, wrap=tkinter.WORD)
    text.insert(END, "Refresh image: \t>Click left mouse button on image< \n"
                     "Move image: \t\t>Keep left mouse button pressed on image and move it<\n"
                     "Move left: \t\t>a Key<\n"
                     "\t\t>Left arrow key<\n"
                     "Move up: \t\t>w Key<\n"
                     "\t\t>Upper arrow key<\n"
                     "Move down: \t\t>s Key<\n"
                     "\t\t>Lower arrow key<\n"
                     "Move right: \t\t>d Key<\n"
                     "\t\t>right arrow key<\n"
                     "Zoom in/ out: \t >Scroll with mousewheel with the mouse on the image<\n"
                     "\t\t>Scroll with two fingers on mousepad while the mouse is on the image <\n"
                     "Zoom In: \t\t>Right bracket key< ]\n"
                     "Zoom out: \t\t>Left bracket key< [\n"
                     "Reinitialize: \t >Enter key<\n"
                     "Exit program: \t >Escape key<")
    text.pack(pady=10, padx=10, fill=tkinter.BOTH, expand=False)
    text.config(state=tkinter.DISABLED)
    ok_button = Button(CommandsPopUp, text="Understood", command=CommandsPopUp.destroy)
    ok_button.pack()


def Help(): #This is info, but I renamed it to not be confused with Help in the menu bar
    HelpPopUp = Toplevel(root)
    HelpPopUp.title("Info")
    HelpPopUp.geometry("1200x450")

    text = Text(HelpPopUp, wrap=tkinter.WORD)
    text.insert(END, "Thank you for checking out our project!\n"
                     "\n"
                     "Functionalities:\n"
                     "-Mandelbrot set\n"
                     "-Julia set with adjustable variables\n"
                     "-Coordinate system for Mandelbrot- and Julia set\n"
                     "-Save picture of current image\n"
                     "-Customizable quality buffer during navigation\n"
                     "-Adjustable resolutions\n"
                     "-Adjustable zoom and move speed\n"
                     "-Progression bar\n"
                     "-Example images\n"
                     "-Different color profiles\n"
                     "\n"
                     "See Help>Shortcuts for a list of usefull shortcuts such as how to navigate the image.\n"
                     "Kernel mode tells the system how long to wait for a user input before starting computing functions. Turning this off will make the program faster, but less responsive.\n"
                     "The crosshair indicates where the zoom function is centered on.\n"
                     "Input is disabled while building the Mandelbrot or Julia image.\n"
                     "A high quality buffer will greatly increase performance during navigating.\n"
                     "Exit the program by File>Exit, with shortcut 'Escape', or by closing the window.\n"
                     "\n"
                     "Click 'Understood' to close this popup.")

    text.pack(pady=10, padx=10, fill=tkinter.BOTH, expand=False)
    text.config(state=tkinter.DISABLED)
    ok_button = Button(HelpPopUp, text="Understood", command=HelpPopUp.destroy)
    ok_button.pack()


"""

GUI SETUP
v
"""

# ALL the GUI goes underneath here
def DrawBackgroundText(): #The beautiful credits in the background. Expand the frame to see it even better
    BgTemp = tkinter.Canvas(root, width=GridSize, height=200, bg="DarkSlateGray")
    BgTemp.place(x=0, y=0, relwidth=1, relheight=1)
    for i in range(20):
        for j in range(20):
            x_pos = i * 100
            y_pos = j * 50
            BgTemp.create_text(x_pos, y_pos, angle=45, text="Made by Jeroen&Rolf", font=("Arial", 10), fill="DarkGray")

def loadscreen(progress): #Progression bar
    LoadCanvas.delete("all")
    loading = GridSize / 100 * progress
    LoadCanvas.create_rectangle(0, 0, loading, 15, fill="Blue")
    root.update()

# Screen setup
root = tkinter.Tk()
root.title("Man-Dell-bro")

DrawBackgroundText()

LeftFrame = tkinter.Frame(root)
LeftFrame.pack(side=tkinter.LEFT, anchor="nw")

MainCanvas = tkinter.Canvas(LeftFrame, width=GridSize, height=GridSize)
MainCanvas.pack(side=tkinter.TOP, anchor="nw", pady=0)
MainCanvas.configure(bg="Gray")

LoadCanvas = tkinter.Canvas(LeftFrame, width=GridSize, height=15)
LoadCanvas.pack(side=tkinter.TOP, anchor="nw", pady=0)
LoadCanvas.configure(bg="Gray")

# Here starts the top Menu bar
# Menu bar
menu_bar = tkinter.Menu(root)

# File menu
file_menu = tkinter.Menu(menu_bar, tearoff=0)
file_menu.add_command(label="Screenshot", command=MakeScreenShot)
file_menu.add_separator()
file_menu.add_command(label="Exit", command=ExitProgram)
menu_bar.add_cascade(label="File", menu=file_menu)

# Color menu
color_menu = tkinter.Menu(menu_bar, tearoff=0)
color_menu.add_command(label="Standard", command=ColorAll)
color_menu.add_command(label="Matrix", command=ColorMatrix)
color_menu.add_command(label="Ice", command=ColorIce)
color_menu.add_command(label="Fire", command=ColorFire)
color_menu.add_command(label="Pastel Zebra", command=ColorZebraPastel)
color_menu.add_command(label="Black and White", command=ColorBlackWhite)
color_menu.add_separator()
color_menu.add_command(label="Gradient", command=ColorSmooth)
menu_bar.add_cascade(label="Color", menu=color_menu)

# Options menu
Options_Menu = tkinter.Menu(menu_bar, tearoff=0)
Options_Menu.add_command(label="Julia", command=ActivateJulia)
Options_Menu.add_separator()

# Scrolldown Size menu
Size_menu = tkinter.Menu(file_menu, tearoff=0)
Size_menu.add_command(label="Small (200x200)", command=lambda: AdjustGridSize(200))
Size_menu.add_command(label="Standard (400x400)", command=lambda: AdjustGridSize(400))
Size_menu.add_command(label="Big (600x600)", command=lambda: AdjustGridSize(600))
Size_menu.add_command(label="Huge (760x760)", command=lambda: AdjustGridSize(760))
Options_Menu.add_cascade(label="Screen resolution", menu=Size_menu)

# Scrolldown Speed menu
ScrollSpeed_Menu = tkinter.Menu(file_menu, tearoff=0)
ScrollSpeed_Menu.add_command(label="Snail (10%)", command=lambda: AdjustScrollSpeed(1.1))
ScrollSpeed_Menu.add_command(label="Slow (50%)", command=lambda: AdjustScrollSpeed(1.5))
ScrollSpeed_Menu.add_command(label="Normal (100%)", command=lambda: AdjustScrollSpeed(2))
ScrollSpeed_Menu.add_command(label="Fast (200%)", command=lambda: AdjustScrollSpeed(4))
ScrollSpeed_Menu.add_command(label="I am speed (500%)", command=lambda: AdjustScrollSpeed(10))
Options_Menu.add_cascade(label="Zoom velocity", menu=ScrollSpeed_Menu)

Options_Menu.add_command(label="Show cross", command=ShowCross)
Options_Menu.add_command(label="Kernel mode", command=UserFriendly)
menu_bar.add_cascade(label="Options", menu=Options_Menu)

# Hall of fame menu
HallOfFame_Menu = tkinter.Menu(menu_bar, tearoff=0)
HallOfFame_Menu.add_command(label="Image A", command=Picture1)
HallOfFame_Menu.add_command(label="Image B", command=Picture2)
HallOfFame_Menu.add_command(label="Image C", command=Picture3)
HallOfFame_Menu.add_command(label="Image D", command=Picture4)
HallOfFame_Menu.add_command(label="Image E", command=Picture5)
HallOfFame_Menu.add_command(label="Image F", command=Picture6)
HallOfFame_Menu.add_command(label="Image G", command=Picture7)
HallOfFame_Menu.add_command(label="Image H", command=Picture8)

menu_bar.add_cascade(label="Examples", menu=HallOfFame_Menu)

# Help menu
Help_Menu = tkinter.Menu(menu_bar, tearoff=0)
Help_Menu.add_command(label="Shortcuts", command=Commands)
Help_Menu.add_command(label="Credits", command=Credits)
menu_bar.add_cascade(label="Help", menu=Help_Menu)

root.config(menu=menu_bar)

# Here starts RightFrame GUI
# Parameters visuals
RightFrame = tkinter.Frame(root)
RightFrame.pack(side=tkinter.LEFT, anchor="nw", padx=10, pady=10)
RightFrame.configure(bg="DarkSlateGray", borderwidth=3, highlightbackground="White", highlightthickness=2)
PosXLabel = tkinter.Label(RightFrame, text="Position X")
PosXLabel.pack(side=tkinter.TOP, fill=tkinter.X)

PosXNum = tkinter.Entry(RightFrame, width=10)
PosXNum.pack(side=tkinter.TOP, fill=tkinter.X)

# Enter position Y
PosYLabel = tkinter.Label(RightFrame, text="Position Y")
PosYLabel.pack(side=tkinter.TOP, fill=tkinter.X)

PosYNum = tkinter.Entry(RightFrame, width=10)
PosYNum.pack(side=tkinter.TOP, fill=tkinter.X)

# Enter zoom
ZoomLabel = tkinter.Label(RightFrame, text="Zoom")
ZoomLabel.pack(side=tkinter.TOP, fill=tkinter.X)

ZoomNum = tkinter.Entry(RightFrame, width=10)
ZoomNum.pack(side=tkinter.TOP, fill=tkinter.X)

# Enter iterations
IterationsLabel = tkinter.Label(RightFrame, text="Iterations")
IterationsLabel.pack(side=tkinter.TOP, fill=tkinter.X)

IterationsNum = tkinter.Entry(RightFrame, width=10)
IterationsNum.pack(side=tkinter.TOP, fill=tkinter.X)

# Initialise button
EnterButton = tkinter.Button(RightFrame, text="Initialize", command=Reinitialize)
EnterButton.pack(pady=10, fill=tkinter.X)

# New frame for the plus and minus buttons
ZoomFrame = tkinter.Frame(RightFrame)
ZoomFrame.pack(pady=0)
ZoomFrame.configure(bg="DarkSlateGray")

ZoomLabel = tkinter.Label(ZoomFrame, text="Zoom")
ZoomLabel.pack(side=tkinter.TOP, fill=tkinter.X)

# ZoomIn button
PlusButton = tkinter.Button(ZoomFrame, text="+", font=14, width=5, command=lambda: RightBracketKey(None))
PlusButton.pack(side=tkinter.LEFT, padx=0)

# ZoomOut button
MinusButton = tkinter.Button(ZoomFrame, text="-", font=14, width=5, command=lambda: LeftBracketKey(None))
MinusButton.pack(side=tkinter.LEFT, padx=0)

# New frame for the qualitySlider
QualityFrame = tkinter.Frame(RightFrame)
QualityFrame.pack(pady=0, fill=tkinter.X)
QualityFrame.configure(bg="DarkSlateGray")

QualitySliderNum = tkinter.Scale(RightFrame, from_=3, to=10, orient=tkinter.HORIZONTAL, label="Buffer quality",
                                 showvalue=False, command=QualitySlider)
QualitySliderNum.pack(pady=10, fill=tkinter.X)
QualitySliderNum.set(5)

JuliaSliderCNum = tkinter.Scale(RightFrame, from_=-100, to=100, orient=tkinter.HORIZONTAL, label="Julia Constant",
                                showvalue=False, command=JuliaC)
JuliaSliderCNum.pack(pady=0, fill=tkinter.X)
JuliaSliderCNum.set(5)

JuliaSliderINum = tkinter.Scale(RightFrame, from_=-100, to=100, orient=tkinter.HORIZONTAL, label="Julia Imaginary",
                                showvalue=False, command=JuliaI)
JuliaSliderINum.pack(pady=0, fill=tkinter.X)
JuliaSliderINum.set(5)

JuliaSliderCNum.destroy()
JuliaSliderINum.destroy()

# Help button
HelpButton = tkinter.Button(RightFrame, text="Info", command=Help)
HelpButton.pack(pady=0, side=tkinter.LEFT, anchor='nw')


"""

BINDINGS
v
"""

# I/O bindings
root.bind(']', RightBracketKey)
root.bind('[', LeftBracketKey)
root.bind('j', JuliaKey)
root.bind('a', AKey)
root.bind('w', WKey)
root.bind('s', SKey)
root.bind('d', DKey)
root.bind('<Left>', AKey)
root.bind('<Up>', WKey)
root.bind('<Down>', SKey)
root.bind('<Right>', DKey)
root.bind('<Return>', EnterKey)
root.bind('<Escape>', EscKey)
MainCanvas.bind("<ButtonPress-1>", MousePress)
root.bind("<B1-Motion>", MouseMove)
MainCanvas.bind("<ButtonRelease-1>", MouseRelease)
MainCanvas.bind("<MouseWheel>", Scroll)
QualitySliderNum.bind("<ButtonRelease-1>", on_slider_release)


"""

START PROGRAM
v
"""

# Here the program launches for real
Main()
root.mainloop()