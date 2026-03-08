import json
import os
import subprocess
import shutil

wallpaper_path = ""
mv_path = ""
audio_path = ""
cover_path = ""
#thumb_path = ""
#bg_path = ""

def fillPaths():
    global wallpaper_path, mv_path, audio_path, cover_path, thumb_path
    with open("config.json", "r") as f:
        data = json.load(f)
        wallpaper_path = data["wallpaper_path"]
        mv_path = wallpaper_path + "\\" + "mv"
        audio_path = wallpaper_path + "\\" + "music"
        cover_path = wallpaper_path + "\\" + "cover"
        thumb_path = wallpaper_path + "\\" + "thumb"
        bg_path = wallpaper_path + "\\" + "background"

def writeDebugFile():
    with open("debug.txt", "w") as file:
        file.write(wallpaper_path + "\n")
        file.write(mv_path + "\n")
        file.write(audio_path + "\n")
        file.write(cover_path + "\n")
        file.write(thumb_path + "\n")

def loadDataJson():
    with open("data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
        print(data)

def moveVideoToWallpaper(inputfile):
    inputfile = os.path.abspath(inputfile)
    os.makedirs(mv_path, exist_ok=True)
    shutil.move(inputfile, mv_path)

def convertVideos():
    videoPath = "./VideosAMeter"
    webmPath = "./WebmVideos"

    files = os.listdir(videoPath)
    absaudiopath = os.path.abspath(audio_path)

    for f in files:
        print(f)
        input_file = os.path.join(videoPath, f)
        filename, filetype = os.path.splitext(f)
        output_file = os.path.join(webmPath, filename + ".webm")


        os.makedirs(absaudiopath, exist_ok=True)
        audio_command = ['ffmpeg', '-y', '-i', input_file, os.path.join(absaudiopath, filename + ".mp3")]
        subprocess.call(audio_command)

        if filetype != "webm":
            command = ['ffmpeg', '-y', '-i', input_file, '-c:v', 'libvpx-vp9', '-crf', '21', '-b:v', '0', '-row-mt', '1', '-cpu-used', '4', '-threads', '0', '-c:a', 'libopus', '-b:a', '128k', output_file]
            subprocess.run(command, check=True)
        else:
            absinputfile = os.path.abspath(input_file)
            os.makedirs(mv_path, exist_ok=True)
            shutil.move(absinputfile, mv_path)

        moveVideoToWallpaper(output_file)

def convertImages():
    imagePath = "./ImagenesAMeter"
    absimagepath = os.path.abspath(imagePath)
    os.makedirs(absimagepath, exist_ok=True)
    abscoverpath = os.path.abspath(cover_path)
    os.makedirs(abscoverpath, exist_ok=True)
    absthumbpath = os.path.abspath(thumb_path)
    os.makedirs(absthumbpath, exist_ok=True)

    files = os.listdir(imagePath)
    for f in files:
        input_file = os.path.join(imagePath, f)
        filename, filetype = os.path.splitext(f)
        if filetype.lower() != ".jpg":
            image_command = ['ffmpeg', '-y', '-i', input_file, os.path.join(abscoverpath, filename + ".jpg")]
            subprocess.call(image_command)
            #shutil.copy(os.path.join(abscoverpath, filename + ".jpg"), bg_path)
        else:
            shutil.move(os.path.join(absimagepath, filename + ".jpg"), abscoverpath)
            #shutil.copy(os.path.join(abscoverpath, filename + ".jpg"), bg_path)
        thumb_command = ["ffmpeg", '-y', '-i', os.path.join(abscoverpath, filename + ".jpg"), "-vf", "scale=-1:720",os.path.join(absthumbpath,filename + ".jpg")]
        #subprocess.call(thumb_command)

def clearWebmVideos():
    webmPath = "./WebmVideos"
    for f in os.listdir(webmPath):
        p = os.path.join(webmPath, f)
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)

def appendJSON():
    json_path = os.path.join(wallpaper_path, "data.json")

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    videoPath = "./VideosAMeter"
    files = os.listdir(videoPath)
    for f in files:
        filename, filetype = os.path.splitext(f)
        song_name = filename

        new_entry = {
            "title": {
                "ja": song_name,
                "ko": song_name
            },
            "artist": {
                "ja": "",
                "ko": ""
            },
            "musicFile": "music/"+ song_name +".mp3",
            "coverImage": "cover/"+ song_name +".jpg",
            "default": False,
            "default_bg": 18,
            "mv": "mv/"+ song_name +".webm",
            "subtitle": {
                "ja": "",
                "ko": ""
            }
        }
        print(new_entry)
        data.append(new_entry)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    loadDataJson()
    clearWebmVideos()
    fillPaths()
    appendJSON()
    writeDebugFile()
    convertImages()
    convertVideos()


main()