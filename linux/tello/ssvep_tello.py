from __future__ import absolute_import, division
import multiprocessing
import time
from scipy.signal import cheby1, cheb1ord, resample
import pandas as pd
from psychopy import gui, visual, core, data, logging
from psychopy.constants import (NOT_STARTED, STARTED, FINISHED)
from numpy import (sin, pi, )
import os  # handy system and path functions
from psychopy.hardware import keyboard
import fbcca
import numpy as np
from lsl_received_data import received_data
from djitellopy import Tello, tello


def env_bool(name, default=True):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off"}


def decorator(func):
    def wrapper(*args, **kwargs):
        try:
            res = func(*args, **kwargs)
            return res
        except Exception as e:
            print("执行函数：{}，出现异常：{}".format(func.__name__, e))
    return wrapper


if __name__ == '__main__':
    _thisDir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(_thisDir)
    save_path = os.path.join(_thisDir, "eeg_data")
    os.makedirs(save_path, exist_ok=True)
    os.makedirs(os.path.join(_thisDir, "data"), exist_ok=True)
    display_width = int(os.environ.get("SSVEP_WIDTH", "1920"))
    display_height = int(os.environ.get("SSVEP_HEIGHT", "1080"))
    display_screen = int(os.environ.get("SSVEP_SCREEN", "0"))
    display_fullscreen = env_bool("SSVEP_FULLSCREEN", True)
    eeg_sample_rate = int(os.environ.get("BCI_SAMPLE_RATE", "500"))
    # 开启记录数据程序
    queue = multiprocessing.Queue()
    process = multiprocessing.Process(target=received_data, args=(queue, save_path))
    process.start()

    # time of stimulation
    trial_dura = 5

    psychopyVersion = '3.2.4'
    expName = 'tello_control'  # from the Builder filename that created this script
    expInfo = {'participant': '', 'session': '001'}
    dlg = gui.DlgFromDict(dictionary=expInfo, sortKeys=False, title=expName)
    if dlg.OK == False:
        core.quit()  # user pressed cancel
    expInfo['date'] = data.getDateStr()  # add a simple timestamp
    expInfo['expName'] = expName

    # Data file name stem = absolute path + name; later add .psyexp, .csv, .log, etc
    filename = _thisDir + os.sep + u'data/%s_%s_%s' % (expInfo['participant'], expName, expInfo['date'])

    # save a log file for detail verbose info
    # logFile = logging.LogFile(filename + '.log', level=logging.EXP)
    # logging.console.setLevel(logging.WARNING)  # this outputs to the screen, not a file

    endExpNow = False  # flag for 'escape' or other condition => quit the exp
    frameTolerance = 0.001  # how close to onset before 'same' frame

    # Start Code - component code to be run before the window creation

    # Setup the Window
    win = visual.Window(
        size=[display_width, display_height], fullscr=display_fullscreen, screen=display_screen,
        winType='pyglet', allowGUI=False, allowStencil=False,
        monitor='testMonitor', color=[-1.000, -1.000, -1.000], colorSpace='rgb',
        blendMode='avg', useFBO=True,
        units='height')
    # store frame rate of monitor if we can measure it
    expInfo['frameRate'] = win.getActualFrameRate()
    if expInfo['frameRate'] != None:
        frameDur = 1.0 / round(expInfo['frameRate'])
        print("frameRate", round(expInfo['frameRate']))
    else:
        frameDur = 1.0 / 60.0  # could not measure, so guess

    # create a default keyboard (e.g. to check for escape)
    defaultKeyboard = keyboard.Keyboard()

    # Initialize components for Routine "instr"
    instrClock = core.Clock()
    text = visual.TextStim(win=win, name='text',
                           text='脑机接口\n\n无人机控制\n\n按"空格"继续\n\n可随时按"ESC"退出',
                           font='Arial',
                           units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                           color='white', colorSpace='rgb', opacity=1,
                           languageStyle='LTR',
                           depth=0.0)

    key_resp = keyboard.Keyboard()
    # instr Begin Experiment
    Freq = np.array([8.00, 9.00, 10.00, 11.00, 12.00, 13.00, 14.00, 15.00])
    Phas = np.array([0, 0.15, 0.3, 0.45, 0.60, 0.75, 0.9, 0])

    varpy = [600, 90]

    screen_long = display_width
    screen_width = display_height
    x0 = screen_long * 0 / 4 - screen_long / 2
    x1 = screen_long * 1 / 4 - screen_long / 2
    x2 = screen_long * 2 / 4 - screen_long / 2
    x3 = screen_long * 3 / 4 - screen_long / 2
    x4 = screen_long * 4 / 4 - screen_long / 2
    # x5 = screen_long * 2 / 8 - screen_long / 2

    y0 = screen_width * 0 / 4 - screen_width / 2
    y1 = screen_width * 1 / 4 - screen_width / 2
    y2 = screen_width * 2 / 4 - screen_width / 2
    y3 = screen_width * 3 / 4 - screen_width / 2
    y4 = screen_width * 4 / 4 - screen_width / 2
    # y5 = screen_width * 6 / 8 - screen_width / 2

    mylocation = [
        [(x0 + x1) / 2, (y3 + y4) / 2],  ##上升
        [x2, (y3 + y4) / 2],  ##前进
        [(x0 + x1) / 2, (y0 + y1) / 2],  ##起飞
        [(x0 + x1) / 2, y2],  ##左转
        # [x5, y5],                        ##悬停
        [(x3 + x4) / 2, y2],  ##右转
        [(x3 + x4) / 2, (y0 + y1) / 2],  ##降落
        [x2, (y0 + y1) / 2],  ##后退
        [(x3 + x4) / 2, (y3 + y4) / 2]  ##下降
    ]

    size_w = 400
    size_h = 400
    order_lst = ['上升', '前进', '起飞', '左转', '右转', '降落', '后退', '下降']
    # Initialize components for Routine "cue"
    cueClock = core.Clock()
    command_0 = visual.TextStim(win=win, name='text',
                                text='脑机接口\n\n无人机控制\n\n按"空格"继续\n\n可随时按"ESC"退出',
                                font='Arial',
                                units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                                color='white', colorSpace='rgb', opacity=1,
                                languageStyle='LTR',
                                depth=0.0)
    polygon_0 = visual.Rect(
        win=win, name='polygon_0', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=[1, 1, 1], fillColorSpace='rgb',
        opacity=1, depth=0.0, interpolate=True)
    order_0 = visual.TextStim(win=win, name='text',
                              text='上升',
                              font='Arial',
                              units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                              color='white', colorSpace='rgb', opacity=1,
                              languageStyle='LTR',
                              depth=0.0)

    polygon_1 = visual.Rect(
        win=win, name='polygon_1', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=[1, 1, 1], fillColorSpace='rgb',
        opacity=1, depth=-1.0, interpolate=True)
    order_1 = visual.TextStim(win=win, name='text',
                              text='前进',
                              font='Arial',
                              units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                              color='white', colorSpace='rgb', opacity=1,
                              languageStyle='LTR',
                              depth=-1.0)

    polygon_2 = visual.Rect(
        win=win, name='polygon_2', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=[1, 1, 1], fillColorSpace='rgb',
        opacity=1, depth=-2.0, interpolate=True)
    order_2 = visual.TextStim(win=win, name='text',
                              text='起飞',
                              font='Arial',
                              units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                              color='white', colorSpace='rgb', opacity=1,
                              languageStyle='LTR',
                              depth=-2.0)

    polygon_3 = visual.Rect(
        win=win, name='polygon_3', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=[1, 1, 1], fillColorSpace='rgb',
        opacity=1, depth=-3.0, interpolate=True)
    order_3 = visual.TextStim(win=win, name='text',
                              text='左转',
                              font='Arial',
                              units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                              color='white', colorSpace='rgb', opacity=1,
                              languageStyle='LTR',
                              depth=-3.0)

    polygon_4 = visual.Rect(
        win=win, name='polygon_5', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=[1, 1, 1], fillColorSpace='rgb',
        opacity=1, depth=-5.0, interpolate=True)
    order_4 = visual.TextStim(win=win, name='text',
                              text='右转',
                              font='Arial',
                              units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                              color='white', colorSpace='rgb', opacity=1,
                              languageStyle='LTR',
                              depth=-5.0)

    polygon_5 = visual.Rect(
        win=win, name='polygon_6', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=[1, 1, 1], fillColorSpace='rgb',
        opacity=1, depth=-6.0, interpolate=True)
    order_5 = visual.TextStim(win=win, name='text',
                              text='降落',
                              font='Arial',
                              units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                              color='white', colorSpace='rgb', opacity=1,
                              languageStyle='LTR',
                              depth=-6.0)

    polygon_6 = visual.Rect(
        win=win, name='polygon_7', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=[1, 1, 1], fillColorSpace='rgb',
        opacity=1, depth=-7.0, interpolate=True)
    order_6 = visual.TextStim(win=win, name='text',
                              text='后退',
                              font='Arial',
                              units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                              color='white', colorSpace='rgb', opacity=1,
                              languageStyle='LTR',
                              depth=-7.0)

    polygon_7 = visual.Rect(
        win=win, name='polygon_8', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=[1, 1, 1], fillColorSpace='rgb',
        opacity=1, depth=-8.0, interpolate=True)
    order_7 = visual.TextStim(win=win, name='text',
                              text='下降',
                              font='Arial',
                              units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                              color='white', colorSpace='rgb', opacity=1,
                              languageStyle='LTR',
                              depth=-8.0)
    # ------------
    loop_id = -1

    # Initialize components for Routine "trial"
    trialClock = core.Clock()

    polygon_trial_0 = visual.Rect(
        win=win, name='polygon_trial_0', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=1.0, fillColorSpace='rgb',
        opacity=1, depth=0.0, interpolate=True)
    order_trial_0 = visual.TextStim(win=win, name='text',
                                    text='上升',
                                    font='Arial',
                                    units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                                    color='white', colorSpace='rgb', opacity=1,
                                    languageStyle='LTR',
                                    depth=0.0)

    polygon_trial_1 = visual.Rect(
        win=win, name='polygon_trial_1', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=1.0, fillColorSpace='rgb',
        opacity=1, depth=-1.0, interpolate=True)
    order_trial_1 = visual.TextStim(win=win, name='text',
                                    text='前进',
                                    font='Arial',
                                    units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                                    color='white', colorSpace='rgb', opacity=1,
                                    languageStyle='LTR',
                                    depth=-1.0)

    polygon_trial_2 = visual.Rect(
        win=win, name='polygon_trial_2', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=1.0, fillColorSpace='rgb',
        opacity=1, depth=-2.0, interpolate=True)
    order_trial_2 = visual.TextStim(win=win, name='text',
                                    text='起飞',
                                    font='Arial',
                                    units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                                    color='white', colorSpace='rgb', opacity=1,
                                    languageStyle='LTR',
                                    depth=-2.0)

    polygon_trial_3 = visual.Rect(
        win=win, name='polygon_trial_3', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=1.0, fillColorSpace='rgb',
        opacity=1, depth=-3.0, interpolate=True)
    order_trial_3 = visual.TextStim(win=win, name='text',
                                    text='左转',
                                    font='Arial',
                                    units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                                    color='white', colorSpace='rgb', opacity=1,
                                    languageStyle='LTR',
                                    depth=-3.0)

    # polygon_trial_4 = visual.Rect(
    #     win=win, name='polygon_trial_4', units='pix',
    #     width=[1.0, 1.0][0], height=[1.0, 1.0][1],
    #     ori=0, pos=[0, 0],
    #     lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
    #     fillColor=1.0, fillColorSpace='rgb',
    #     opacity=1, depth=-4.0, interpolate=True)
    # order_trial_4 = visual.TextStim(win=win, name='text',
    #                                 text='悬停',
    #                                 font='Arial',
    #                                 units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
    #                                 color='white', colorSpace='rgb', opacity=1,
    #                                 languageStyle='LTR',
    #                                 depth=-4.0)

    polygon_trial_4 = visual.Rect(
        win=win, name='polygon_trial_4', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=[1, 1, 1], fillColorSpace='rgb',
        opacity=1, depth=-5.0, interpolate=True)
    order_trial_4 = visual.TextStim(win=win, name='text',
                                    text='右转',
                                    font='Arial',
                                    units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                                    color='white', colorSpace='rgb', opacity=1,
                                    languageStyle='LTR',
                                    depth=-5.0)

    polygon_trial_5 = visual.Rect(
        win=win, name='polygon_trial_5', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=1.0, fillColorSpace='rgb',
        opacity=1, depth=-6.0, interpolate=True)
    order_trial_5 = visual.TextStim(win=win, name='text',
                                    text='降落',
                                    font='Arial',
                                    units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                                    color='white', colorSpace='rgb', opacity=1,
                                    languageStyle='LTR',
                                    depth=-6.0)

    polygon_trial_6 = visual.Rect(
        win=win, name='polygon_trial_6', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=1.0, fillColorSpace='rgb',
        opacity=1, depth=-7.0, interpolate=True)
    order_trial_6 = visual.TextStim(win=win, name='text',
                                    text='后退',
                                    font='Arial',
                                    units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                                    color='white', colorSpace='rgb', opacity=1,
                                    languageStyle='LTR',
                                    depth=-7.0)

    polygon_trial_7 = visual.Rect(
        win=win, name='polygon_trial_7', units='pix',
        width=[1.0, 1.0][0], height=[1.0, 1.0][1],
        ori=0, pos=[0, 0],
        lineWidth=1, lineColor=[1, 1, 1], lineColorSpace='rgb',
        fillColor=1.0, fillColorSpace='rgb',
        opacity=1, depth=-8.0, interpolate=True)
    order_trial_7 = visual.TextStim(win=win, name='text',
                                    text='下降',
                                    font='Arial',
                                    units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                                    color='white', colorSpace='rgb', opacity=1,
                                    languageStyle='LTR',
                                    depth=-8.0)

    # Create some handy timers
    globalClock = core.Clock()  # to track the time since experiment started
    routineTimer = core.CountdownTimer()  # to track time remaining of each (non-slip) routine

    # ------Prepare to start Routine "instr"-------
    # update component parameters for each repeat
    key_resp.keys = []
    key_resp.rt = []
    # keep track of which components have finished
    instrComponents = [text, key_resp]
    for thisComponent in instrComponents:
        thisComponent.tStart = None
        thisComponent.tStop = None
        thisComponent.tStartRefresh = None
        thisComponent.tStopRefresh = None
        if hasattr(thisComponent, 'status'):
            thisComponent.status = NOT_STARTED
    # reset timers
    t = 0
    _timeToFirstFrame = win.getFutureFlipTime(clock="now")
    instrClock.reset(-_timeToFirstFrame)  # t0 is time of first possible flip
    frameN = -1
    continueRoutine = True

    tello = Tello()

    decorator(tello.connect)()
    decorator(tello.set_speed)(10)  # 设置 tello 速度

    # -------Run Routininstre ""-------
    while continueRoutine:

        # get current time
        t = instrClock.getTime()
        tThisFlip = win.getFutureFlipTime(clock=instrClock)
        tThisFlipGlobal = win.getFutureFlipTime(clock=None)
        frameN = frameN + 1  # number of completed frames (so 0 is the first frame)
        # update/draw components on each frame

        # *text* updates
        if text.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
            # keep track of start time/frame for later
            text.frameNStart = frameN  # exact frame index
            text.tStart = t  # local t and not account for scr refresh
            text.tStartRefresh = tThisFlipGlobal  # on global time
            win.timeOnFlip(text, 'tStartRefresh')  # time at next scr refresh
            text.setAutoDraw(True)

        # *key_resp* updates
        waitOnFlip = False
        if key_resp.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
            # keep track of start time/frame for later
            key_resp.famreNStart = frameN  # exact frame index
            key_resp.tStart = t  # local t and not account for scr refresh
            key_resp.tStartRefresh = tThisFlipGlobal  # on global time
            win.timeOnFlip(key_resp, 'tStartRefresh')  # time at next scr refresh
            key_resp.status = STARTED
            # keyboard checking is just starting
            win.callOnFlip(key_resp.clearEvents, eventType='keyboard')  # clear events on next screen flip
        if key_resp.status == STARTED and not waitOnFlip:
            theseKeys = key_resp.getKeys(keyList=['space'], waitRelease=False)
            if len(theseKeys):
                theseKeys = theseKeys[0]  # at least one key was pressed

                # check for quit:
                if "escape" == theseKeys:
                    endExpNow = True
                # a response ends the routine
                continueRoutine = False

        # check for quit (typically the Esc key)
        if endExpNow or defaultKeyboard.getKeys(keyList=["escape"]):
            core.quit()
            decorator(tello.land)()
 
            # check if all components have finished
        if not continueRoutine:  # a component has requested a forced-end of Routine
            break
        continueRoutine = False  # will revert to True if at least one component still running
        for thisComponent in instrComponents:
            if hasattr(thisComponent, "status") and thisComponent.status != FINISHED:
                continueRoutine = True
                break  # at least one component has not yet finished

        # refresh the screen
        if continueRoutine:  # don't flip if this routine is over or we'll get a blank screen
            win.flip()

    # -------Ending Routine "instr"-------
    for thisComponent in instrComponents:
        if hasattr(thisComponent, "setAutoDraw"):
            thisComponent.setAutoDraw(False)
    # the Routine "instr" was not non-slip safe, so reset the non-slip timer
    routineTimer.reset()

    # set up handler to look after randomisation of conditions etc
    trials = data.TrialHandler(nReps=100, method='random',
                               extraInfo=expInfo, originPath=-1,
                               trialList=[None],
                               seed=None, name='trials')

    thisTrial = trials.trialList[0]  # so we can initialise stimuli with some values
    # abbreviate parameter names if possible (e.g. rgb = thisTrial.rgb)
    if thisTrial != None:
        for paramName in thisTrial:
            exec('{} = thisTrial[paramName]'.format(paramName))
    result = 0

    for thisTrial in trials:
        restim = visual.TextStim(win, "识别结果：" + order_lst[result - 1], font='Arial',
                                 units='pix', pos=(0, 0), height=50, wrapWidth=None, ori=0,
                                 color='white', colorSpace='rgb', opacity=1,
                                 languageStyle='LTR',
                                 depth=0.0)
        currentLoop = trials
        # abbreviate parameter names if possible (e.g. rgb = thisTrial.rgb)
        if thisTrial != None:
            for paramName in thisTrial:
                exec('{} = thisTrial[paramName]'.format(paramName))

        # ------Prepare to start Routine "cue"-------
        routineTimer.add(1.000000)
        # update component parameters for each repeat
        polygon_0.setPos((mylocation[0][0], mylocation[0][1]))
        order_0.setPos((mylocation[0][0], mylocation[0][1]))
        polygon_0.setSize((size_w, size_h))

        polygon_1.setPos((mylocation[1][0], mylocation[1][1]))
        order_1.setPos((mylocation[1][0], mylocation[1][1]))
        polygon_1.setSize((size_w, size_h))

        polygon_2.setPos((mylocation[2][0], mylocation[2][1]))
        order_2.setPos((mylocation[2][0], mylocation[2][1]))
        polygon_2.setSize((size_w, size_h))

        polygon_3.setPos((mylocation[3][0], mylocation[3][1]))
        order_3.setPos((mylocation[3][0], mylocation[3][1]))
        polygon_3.setSize((size_w, size_h))

        polygon_4.setPos((mylocation[4][0], mylocation[4][1]))
        order_4.setPos((mylocation[4][0], mylocation[4][1]))
        polygon_4.setSize((size_w, size_h))

        polygon_5.setPos((mylocation[5][0], mylocation[5][1]))
        order_5.setPos((mylocation[5][0], mylocation[5][1]))
        polygon_5.setSize((size_w, size_h))

        polygon_6.setPos((mylocation[6][0], mylocation[6][1]))
        order_6.setPos((mylocation[6][0], mylocation[6][1]))
        polygon_6.setSize((size_w, size_h))

        polygon_7.setPos((mylocation[7][0], mylocation[7][1]))
        order_7.setPos((mylocation[7][0], mylocation[7][1]))
        polygon_7.setSize((size_w, size_h))

        # polygon_8.setPos((mylocation[8][0], mylocation[8][1]))
        # order_8.setPos((mylocation[8][0], mylocation[8][1]))
        # polygon_8.setSize((size_w, size_h))

        # peiyu code cue
        # selecList = [polygon_0, polygon_1, polygon_2, polygon_3, polygon_4, polygon_5, polygon_6, polygon_7, polygon_8]
        selecList = [polygon_0, polygon_1, polygon_2, polygon_3, polygon_4, polygon_5, polygon_6, polygon_7]
        selecList[loop_id % 8].setFillColor([1.000, 1.000, 1.000])  # rgb
        loop_id += 1
        selecList[loop_id % 8].setFillColor([1.000, 1.000, 1.000])  # rgb

        # peiyu code cue End
        # keep track of which components have finished
        # cueComponents = [polygon_0, polygon_1, polygon_2, polygon_3, polygon_4, polygon_5, polygon_6, polygon_7, polygon_8]
        cueComponents = [polygon_0, polygon_1, polygon_2, polygon_3, polygon_4, polygon_5, polygon_6, polygon_7]

        for thisComponent in cueComponents:
            thisComponent.tStart = None
            thisComponent.tStop = None
            thisComponent.tStartRefresh = None
            thisComponent.tStopRefresh = None
            if hasattr(thisComponent, 'status'):
                thisComponent.status = NOT_STARTED
        # reset timers
        t = 0
        _timeToFirstFrame = win.getFutureFlipTime(clock="now")
        cueClock.reset(-_timeToFirstFrame)  # t0 is time of first possible flip
        frameN = -1
        continueRoutine = True

        # -------Run Routine "cue"-------
        while continueRoutine and routineTimer.getTime() > 0:
            # ------------ NEW ADD

            # get current time
            t = cueClock.getTime()
            tThisFlip = win.getFutureFlipTime(clock=cueClock)
            tThisFlipGlobal = win.getFutureFlipTime(clock=None)
            frameN = frameN + 1  # number of completed frames (so 0 is the first frame)
            # update/draw components on each frame

            # *polygon_0* updates
            if polygon_0.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_0.frameNStart = frameN  # exact frame index
                polygon_0.tStart = t  # local t and not account for scr refresh
                polygon_0.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_0, 'tStartRefresh')  # time at next scr refresh
                polygon_0.setAutoDraw(True)
                restim.setAutoDraw(True)
                print(polygon_0.status)
                # print('frameN1:%d'%frameN)
            if polygon_0.status == STARTED:
                # print('frameN2:%d' % frameN)
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_0.tStartRefresh + 1.0 - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_0.tStop = t  # not accounting for scr refresh
                    polygon_0.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_0, 'tStopRefresh')  # time at next scr refresh
                    polygon_0.setAutoDraw(False)
                    # restim.setAutoDraw(False)
                    print('frameN3:%d' % frameN)

            # *polygon_1* updates
            if polygon_1.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # print('frameN4:%d' % frameN)
                # keep track of start time/frame for later
                polygon_1.frameNStart = frameN  # exact frame index
                polygon_1.tStart = t  # local t and not account for scr refresh
                polygon_1.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_1, 'tStartRefresh')  # time at next scr refresh
                polygon_1.setAutoDraw(True)
            if polygon_1.status == STARTED:
                # print('frameN5:%d' % frameN)
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_1.tStartRefresh + 1.0 - frameTolerance:
                    # print('frameN6:%d' % frameN)
                    # keep track of stop time/frame for later
                    polygon_1.tStop = t  # not accounting for scr refresh
                    polygon_1.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_1, 'tStopRefresh')  # time at next scr refresh
                    polygon_1.setAutoDraw(False)

            # *polygon_2* updates
            if polygon_2.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # print('frameN7:%d' % frameN)
                # keep track of start time/frame for later
                polygon_2.frameNStart = frameN  # exact frame index
                polygon_2.tStart = t  # local t and not account for scr refresh
                polygon_2.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_2, 'tStartRefresh')  # time at next scr refresh
                polygon_2.setAutoDraw(True)
            if polygon_2.status == STARTED:
                # print('frameN8:%d' % frameN)
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_2.tStartRefresh + 1.0 - frameTolerance:
                    # print('frameN9:%d' % frameN)
                    # keep track of stop time/frame for later
                    polygon_2.tStop = t  # not accounting for scr refresh
                    polygon_2.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_2, 'tStopRefresh')  # time at next scr refresh
                    polygon_2.setAutoDraw(False)

            # *polygon_3* updates
            if polygon_3.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_3.frameNStart = frameN  # exact frame index
                polygon_3.tStart = t  # local t and not account for scr refresh
                polygon_3.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_3, 'tStartRefresh')  # time at next scr refresh
                polygon_3.setAutoDraw(True)
            if polygon_3.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_3.tStartRefresh + 1.0 - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_3.tStop = t  # not accounting for scr refresh
                    polygon_3.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_3, 'tStopRefresh')  # time at next scr refresh
                    polygon_3.setAutoDraw(False)

            # *polygon_4* updates
            if polygon_4.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_4.frameNStart = frameN  # exact frame index
                polygon_4.tStart = t  # local t and not account for scr refresh
                polygon_4.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_4, 'tStartRefresh')  # time at next scr refresh
                polygon_4.setAutoDraw(True)
            if polygon_4.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_4.tStartRefresh + 1.0 - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_4.tStop = t  # not accounting for scr refresh
                    polygon_4.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_4, 'tStopRefresh')  # time at next scr refresh
                    polygon_4.setAutoDraw(False)

            # *polygon_5* updates
            if polygon_5.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_5.frameNStart = frameN  # exact frame index
                polygon_5.tStart = t  # local t and not account for scr refresh
                polygon_5.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_5, 'tStartRefresh')  # time at next scr refresh
                polygon_5.setAutoDraw(True)
            if polygon_5.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_5.tStartRefresh + 1.0 - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_5.tStop = t  # not accounting for scr refresh
                    polygon_5.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_5, 'tStopRefresh')  # time at next scr refresh
                    polygon_5.setAutoDraw(False)

            # *polygon_6* updates
            if polygon_6.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_6.frameNStart = frameN  # exact frame index
                polygon_6.tStart = t  # local t and not account for scr refresh
                polygon_6.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_6, 'tStartRefresh')  # time at next scr refresh
                polygon_6.setAutoDraw(True)
            if polygon_6.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_6.tStartRefresh + 1.0 - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_6.tStop = t  # not accounting for scr refresh
                    polygon_6.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_6, 'tStopRefresh')  # time at next scr refresh
                    polygon_6.setAutoDraw(False)

            # *polygon_7* updates
            if polygon_7.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_7.frameNStart = frameN  # exact frame index
                polygon_7.tStart = t  # local t and not account for scr refresh
                polygon_7.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_7, 'tStartRefresh')  # time at next scr refresh
                polygon_7.setAutoDraw(True)
            if polygon_7.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_7.tStartRefresh + 1.0 - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_7.tStop = t  # not accounting for scr refresh
                    polygon_7.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_7, 'tStopRefresh')  # time at next scr refresh
                    polygon_7.setAutoDraw(False)

            # check for quit (typically the Esc key)
            if endExpNow or defaultKeyboard.getKeys(keyList=["escape"]):
                core.quit()

            # check if all components have finished
            if not continueRoutine:  # a component has requested a forced-end of Routine
                break
            continueRoutine = False  # will revert to True if at least one component still running
            for thisComponent in cueComponents:
                if hasattr(thisComponent, "status") and thisComponent.status != FINISHED:
                    continueRoutine = True
                    break  # at least one component has not yet finished

            # refresh the screen
            if continueRoutine:  # don't flip if this routine is over or we'll get a blank screen
                win.flip()

        # -------Ending Routine "cue"-------
        for thisComponent in cueComponents:
            if hasattr(thisComponent, "setAutoDraw"):
                thisComponent.setAutoDraw(False)

        # ------Prepare to start Routine "trial"-------
        # update component parameters for each repeat
        polygon_trial_0.setPos((mylocation[0][0], mylocation[0][1]))
        order_trial_0.setPos((mylocation[0][0], mylocation[0][1]))
        polygon_trial_0.setSize((size_w, size_h))

        polygon_trial_1.setPos((mylocation[1][0], mylocation[1][1]))
        order_trial_1.setPos((mylocation[1][0], mylocation[1][1]))
        polygon_trial_1.setSize((size_w, size_h))

        polygon_trial_2.setPos((mylocation[2][0], mylocation[2][1]))
        order_trial_2.setPos((mylocation[2][0], mylocation[2][1]))
        polygon_trial_2.setSize((size_w, size_h))

        polygon_trial_3.setPos((mylocation[3][0], mylocation[3][1]))
        order_trial_3.setPos((mylocation[3][0], mylocation[3][1]))
        polygon_trial_3.setSize((size_w, size_h))

        polygon_trial_4.setPos((mylocation[4][0], mylocation[4][1]))
        order_trial_4.setPos((mylocation[4][0], mylocation[4][1]))
        polygon_trial_4.setSize((size_w, size_h))

        polygon_trial_5.setPos((mylocation[5][0], mylocation[5][1]))
        order_trial_5.setPos((mylocation[5][0], mylocation[5][1]))
        polygon_trial_5.setSize((size_w, size_h))

        polygon_trial_6.setPos((mylocation[6][0], mylocation[6][1]))
        order_trial_6.setPos((mylocation[6][0], mylocation[6][1]))
        polygon_trial_6.setSize((size_w, size_h))

        polygon_trial_7.setPos((mylocation[7][0], mylocation[7][1]))
        order_trial_7.setPos((mylocation[7][0], mylocation[7][1]))
        polygon_trial_7.setSize((size_w, size_h))

        # polygon_trial_8.setPos((mylocation[8][0], mylocation[8][1]))
        # order_trial_8.setPos((mylocation[8][0], mylocation[8][1]))
        # polygon_trial_8.setSize((size_w, size_h))

        # seleclist2 = [polygon_trial_0, polygon_trial_1, polygon_trial_2, polygon_trial_3, polygon_trial_4, polygon_trial_5,
        #               polygon_trial_6,
        #               polygon_trial_7, polygon_trial_8]
        seleclist2 = [polygon_trial_0, polygon_trial_1, polygon_trial_2, polygon_trial_3, polygon_trial_4,
                      polygon_trial_5,
                      polygon_trial_6, polygon_trial_7]
        # keep track of which components have finished
        # trialComponents = [polygon_trial_0, polygon_trial_1, polygon_trial_2, polygon_trial_3, polygon_trial_4,
        #                    polygon_trial_5, polygon_trial_6, polygon_trial_7, polygon_trial_8]
        trialComponents = [polygon_trial_0, polygon_trial_1, polygon_trial_2, polygon_trial_3, polygon_trial_4,
                           polygon_trial_5, polygon_trial_6, polygon_trial_7]
        for thisComponent in trialComponents:
            thisComponent.tStart = None
            thisComponent.tStop = None
            thisComponent.tStartRefresh = None
            thisComponent.tStopRefresh = None
            if hasattr(thisComponent, 'status'):
                thisComponent.status = NOT_STARTED
        # reset timers
        t = 0
        _timeToFirstFrame = win.getFutureFlipTime(clock="now")
        trialClock.reset(-_timeToFirstFrame)  # t0 is time of first possible flip
        frameN = -1
        continueRoutine = True

        queue.put("start-1")
        begin_time = time.time()
        # -------Run Routine "trial"-------
        while continueRoutine:
            # get current time
            t = trialClock.getTime()
            tThisFlip = win.getFutureFlipTime(clock=trialClock)
            tThisFlipGlobal = win.getFutureFlipTime(clock=None)
            frameN = frameN + 1  # number of completed frames (so 0 is the first frame)
            # update/draw components on each frame
            restim.setAutoDraw(False)

            # *polygon_trial_0* updates
            if polygon_trial_0.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_trial_0.frameNStart = frameN  # exact frame index
                polygon_trial_0.tStart = t  # local t and not account for scr refresh
                polygon_trial_0.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_trial_0, 'tStartRefresh')  # time at next scr refresh
                polygon_trial_0.setAutoDraw(True)
                order_trial_0.setAutoDraw(True)
            if polygon_trial_0.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_trial_0.tStartRefresh + trial_dura - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_trial_0.tStop = t  # not accounting for scr refresh
                    polygon_trial_0.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_trial_0, 'tStopRefresh')  # time at next scr refresh
                    polygon_trial_0.setAutoDraw(False)
                    order_trial_0.setAutoDraw(False)
            if polygon_trial_0.status == STARTED:  # only update if drawing
                polygon_trial_0.setFillColor([1, 1, 1], log=False)

            # *polygon_trial_1* updates
            if polygon_trial_1.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_trial_1.frameNStart = frameN  # exact frame index
                polygon_trial_1.tStart = t  # local t and not account for scr refresh
                polygon_trial_1.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_trial_1, 'tStartRefresh')  # time at next scr refresh
                polygon_trial_1.setAutoDraw(True)
                order_trial_1.setAutoDraw(True)
            if polygon_trial_1.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_trial_1.tStartRefresh + trial_dura - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_trial_1.tStop = t  # not accounting for scr refresh
                    polygon_trial_1.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_trial_1, 'tStopRefresh')  # time at next scr refresh
                    polygon_trial_1.setAutoDraw(False)
                    order_trial_1.setAutoDraw(False)
            if polygon_trial_1.status == STARTED:  # only update if drawing
                polygon_trial_1.setFillColor([1, 1, 1], log=False)

            # *polygon_trial_2* updates
            if polygon_trial_2.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_trial_2.frameNStart = frameN  # exact frame index
                polygon_trial_2.tStart = t  # local t and not account for scr refresh
                polygon_trial_2.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_trial_2, 'tStartRefresh')  # time at next scr refresh
                polygon_trial_2.setAutoDraw(True)
                order_trial_2.setAutoDraw(True)
            if polygon_trial_2.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_trial_2.tStartRefresh + trial_dura - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_trial_2.tStop = t  # not accounting for scr refresh
                    polygon_trial_2.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_trial_2, 'tStopRefresh')  # time at next scr refresh
                    polygon_trial_2.setAutoDraw(False)
                    order_trial_2.setAutoDraw(False)
            if polygon_trial_2.status == STARTED:  # only update if drawing
                polygon_trial_2.setFillColor([1, 1, 1], log=False)

            # *polygon_trial_3* updates
            if polygon_trial_3.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_trial_3.frameNStart = frameN  # exact frame index
                polygon_trial_3.tStart = t  # local t and not account for scr refresh
                polygon_trial_3.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_trial_3, 'tStartRefresh')  # time at next scr refresh
                polygon_trial_3.setAutoDraw(True)
                order_trial_3.setAutoDraw(True)
            if polygon_trial_3.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_trial_3.tStartRefresh + trial_dura - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_trial_3.tStop = t  # not accounting for scr refresh
                    polygon_trial_3.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_trial_3, 'tStopRefresh')  # time at next scr refresh
                    polygon_trial_3.setAutoDraw(False)
                    order_trial_3.setAutoDraw(False)
            if polygon_trial_3.status == STARTED:  # only update if drawing
                polygon_trial_3.setFillColor([1, 1, 1], log=False)

            # *polygon_trial_4* updates
            if polygon_trial_4.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_trial_4.frameNStart = frameN  # exact frame index
                polygon_trial_4.tStart = t  # local t and not account for scr refresh
                polygon_trial_4.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_trial_4, 'tStartRefresh')  # time at next scr refresh
                polygon_trial_4.setAutoDraw(True)
                order_trial_4.setAutoDraw(True)
            if polygon_trial_4.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_trial_4.tStartRefresh + trial_dura - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_trial_4.tStop = t  # not accounting for scr refresh
                    polygon_trial_4.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_trial_4, 'tStopRefresh')  # time at next scr refresh
                    polygon_trial_4.setAutoDraw(False)
                    order_trial_4.setAutoDraw(False)
            if polygon_trial_4.status == STARTED:  # only update if drawing
                polygon_trial_4.setFillColor([1, 1, 1], log=False)

            # *polygon_trial_5* updates
            if polygon_trial_5.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_trial_5.frameNStart = frameN  # exact frame index
                polygon_trial_5.tStart = t  # local t and not account for scr refresh
                polygon_trial_5.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_trial_5, 'tStartRefresh')  # time at next scr refresh
                polygon_trial_5.setAutoDraw(True)
                order_trial_5.setAutoDraw(True)
            if polygon_trial_5.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_trial_5.tStartRefresh + trial_dura - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_trial_5.tStop = t  # not accounting for scr refresh
                    polygon_trial_5.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_trial_5, 'tStopRefresh')  # time at next scr refresh
                    polygon_trial_5.setAutoDraw(False)
                    order_trial_5.setAutoDraw(False)
            if polygon_trial_5.status == STARTED:  # only update if drawing
                polygon_trial_5.setFillColor([1, 1, 1], log=False)

            # *polygon_trial_6* updates
            if polygon_trial_6.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_trial_6.frameNStart = frameN  # exact frame index
                polygon_trial_6.tStart = t  # local t and not account for scr refresh
                polygon_trial_6.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_trial_6, 'tStartRefresh')  # time at next scr refresh
                polygon_trial_6.setAutoDraw(True)
                order_trial_6.setAutoDraw(True)
            if polygon_trial_6.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_trial_6.tStartRefresh + trial_dura - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_trial_6.tStop = t  # not accounting for scr refresh
                    polygon_trial_6.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_trial_6, 'tStopRefresh')  # time at next scr refresh
                    polygon_trial_6.setAutoDraw(False)
                    order_trial_6.setAutoDraw(False)
            if polygon_trial_6.status == STARTED:  # only update if drawing
                polygon_trial_6.setFillColor([1, 1, 1], log=False)

            # *polygon_trial_7* updates
            if polygon_trial_7.status == NOT_STARTED and tThisFlip >= 0.0 - frameTolerance:
                # keep track of start time/frame for later
                polygon_trial_7.frameNStart = frameN  # exact frame index
                polygon_trial_7.tStart = t  # local t and not account for scr refresh
                polygon_trial_7.tStartRefresh = tThisFlipGlobal  # on global time
                win.timeOnFlip(polygon_trial_7, 'tStartRefresh')  # time at next scr refresh
                polygon_trial_7.setAutoDraw(True)
                order_trial_7.setAutoDraw(True)
            if polygon_trial_7.status == STARTED:
                # is it time to stop? (based on global clock, using actual start)
                if tThisFlipGlobal > polygon_trial_7.tStartRefresh + trial_dura - frameTolerance:
                    # keep track of stop time/frame for later
                    polygon_trial_7.tStop = t  # not accounting for scr refresh
                    polygon_trial_7.frameNStop = frameN  # exact frame index
                    win.timeOnFlip(polygon_trial_7, 'tStopRefresh')  # time at next scr refresh
                    polygon_trial_7.setAutoDraw(False)
                    order_trial_7.setAutoDraw(False)
            if polygon_trial_7.status == STARTED:  # only update if drawing
                polygon_trial_7.setFillColor([1, 1, 1], log=False)

            Amp = (sin(2 * pi * Freq * frameN / 60 + Phas) - 0.5) * 2

            for idx in range(8):
                seleclist2[idx].setFillColor([Amp[idx]])

            # check for quit (typically the Esc key)
            if endExpNow or defaultKeyboard.getKeys(keyList=["escape"]):
                core.quit()
            # check if all components have finished
            if not continueRoutine:  # a component has requested a forced-end of Routine
                break
            continueRoutine = False  # will revert to True if at least one component still running
            for thisComponent in trialComponents:
                if hasattr(thisComponent, "status") and thisComponent.status != FINISHED:
                    continueRoutine = True
                    break  # at least one component has not yet finished
            # refresh the screen
            if continueRoutine:  # don't flip if this routine is over or we'll get a blank screen
                win.flip()
        queue.put("end")
        print("show trial spend time: ", time.time() - begin_time)
        time.sleep(1)  # 暂停一秒，让存储程序写入脑电数据到硬盘
        def resample_eeg_data(x, resample_fs):
            """
            重新采样 eeg 数据
            resample_fs 重新采样的频率
            """
            resample_list = []
            for channel in range(x.shape[0]):
                resample_list.append(resample(x[channel], resample_fs))
            return np.array(resample_list)

        np_array = pd.read_csv(os.path.join(save_path, "start-1.csv")).to_numpy()
        # 数据格式处理，然后丢入fbcca中分析


        data_len = np_array.shape[0]

        # 取后面四秒的数据进行计算
        print("识别数据形状:{}".format(np_array.shape))
        np_array = np_array[data_len - 4 * eeg_sample_rate: data_len,0:8]

        print("识别数据形状:{}".format(np_array.shape))
        np_array = np_array.transpose(1, 0)
        # 下采样成 250 hz
        np_array = resample_eeg_data(np_array, 250 * 4)
        print("识别数据形状:{}".format(np_array.shape))
        result = fbcca.fbcca_classify(np_array)

        print(result)
        print("result:", result, order_lst[result - 1])

        # result += 1
        order_lst = ['上升', '前进', '起飞', '左转', '右转', '降落', '后退', '下降']
        if result == 1:
            decorator(tello.move_up)(50)
        elif result == 2:
            decorator(tello.move_forward)(50)
        elif result == 3:
            decorator(tello.takeoff)()
        elif result == 4:
            decorator(tello.move_left)(50)
        elif result == 5:
            decorator(tello.move_right)(50)
        elif result == 6:
            decorator(tello.land)()
        elif result == 7:
            decorator(tello.move_back)(50)
        elif result == 8:
            decorator(tello.move_down)(50)

        # -------Ending Routine "trial"-------

        for thisComponent in trialComponents:
            if hasattr(thisComponent, "setAutoDraw"):
                thisComponent.setAutoDraw(False)

        # the Routine "trial" was not non-slip safe, so reset the non-slip timer
        routineTimer.reset()

    # completed 100 repeats of 'trials'

    # Flip one final time so any remaining win.callOnFlip()
    # and win.timeOnFlip() tasks get executed before quitting
    win.flip()

    # these shouldn't be strictly necessary (should auto-save)
    logging.flush()
    win.close()
    core.quit()
    decorator(tello.land)()
