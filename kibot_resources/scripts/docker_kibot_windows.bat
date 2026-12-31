@echo off
REM Opens a shell in the KiBot container with only this project folder available.
REM Set KIBOT_IMAGE to use another image, for example one pinned to a digest.
setlocal

set "VERSION=10"
if "%~1"=="" goto :version_ok
if /I not "%~1"=="-v" goto :usage
set "VERSION=%~2"
if "%VERSION%"=="8" goto :version_ok
if "%VERSION%"=="9" goto :version_ok
if "%VERSION%"=="10" goto :version_ok
goto :usage

:version_ok
if not defined KIBOT_IMAGE set "KIBOT_IMAGE=ghcr.io/inti-cmnb/kicad%VERSION%_auto_full:dev"
for %%I in ("%~dp0..\..") do set "PROJECT=%%~fI"

REM Port 8000 is published to this computer only, not to your network.
docker run --rm -it ^
    --env NO_AT_BRIDGE=1 ^
    --volume="%PROJECT%:/project:rw" ^
    --workdir=/project ^
    -p 127.0.0.1:8000:8000 ^
    --entrypoint /bin/bash ^
    %KIBOT_IMAGE%
exit /b %ERRORLEVEL%

:usage
echo Usage: %~nx0 [-v 8^|9^|10]
exit /b 1
