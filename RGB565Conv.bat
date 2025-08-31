@echo off
REM Drag and drop an MP4 onto this BAT file
if "%~1"=="" (
    echo Please drag and drop an MP4 file onto this BAT file.
    pause
    exit /b
)

REM Call Python script
python "C:\Users\camer\PycharmProjects\ImgArrayConverter\main.py" "%~1"

echo Done!
pause
