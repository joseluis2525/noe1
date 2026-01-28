import os
import textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy import * 
# Use vfx from moviepy directly as confirmed by dir()
from moviepy import vfx

# Script configuration
IMAGE_FILES = [
    {"file": "noelia_graduation.png", "text": "Noelia Tovar: Superación sin límites.\nHoy culmina su carrera de Psicología."},
    {"file": "noelia_pets.png", "text": "Empatía y corazón noble.\nSu felicidad son sus 4 mascotas."},
    {"file": "noelia_father.png", "text": "Su mayor virtud: El amor incondicional.\nCuida de su padre con entrega total."},
]
LOGO_FILE = "logo_noelia.png"
OUTPUT_VIDEO = "video_noelia_v2.mp4"
FONT_PATH = "C:/Windows/Fonts/arial.ttf"
if not os.path.exists(FONT_PATH):
    FONT_PATH = "arial.ttf"

VIDEO_SIZE = (1080, 1920)

def resize_crop(img, size):
    img_ratio = img.width / img.height
    target_ratio = size[0] / size[1]
    if img_ratio > target_ratio:
        new_height = size[1]
        new_width = int(new_height * img_ratio)
        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        left = (new_width - size[0]) // 2
        img = img.crop((left, 0, left + size[0], size[1]))
    else:
        new_width = size[0]
        new_height = int(new_width / img_ratio)
        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        top = (new_height - size[1]) // 2
        img = img.crop((0, top, size[0], top + size[1]))
    return img

def create_text_image(text, size=(1080, 1920)):
    # Create RGBA image
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.truetype(FONT_PATH, 55)
    except:
        font = ImageFont.load_default()
        
    lines = []
    for line in text.split('\n'):
        lines.extend(textwrap.wrap(line, width=30))
    
    # Background bar
    text_height = len(lines) * 80
    bg_top = size[1] - 400 - text_height
    draw.rectangle([(0, bg_top - 50), (size[0], size[1])], fill=(0, 0, 0, 160))
    
    offset = bg_top
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        text_width = bbox[2] - bbox[0]
        x = (size[0] - text_width) / 2
        # Shadow
        draw.text((x+2, offset+2), line, font=font, fill="black")
        # Text
        draw.text((x, offset), line, font=font, fill="white")
        offset += 80
        
    return img

def create_slide_clip(image_path, text, duration=5, size=(1080, 1920)):
    # 1. Background
    bg_img = resize_crop(Image.open(image_path), size)
    bg_clip = ImageClip(np.array(bg_img)).with_duration(duration)
    
    # 2. Text
    txt_img = create_text_image(text, size)
    # Important: Create ImageClip with transparency support
    txt_clip = ImageClip(np.array(txt_img)).with_duration(duration)
    
    # Fade In Text: start at 0.5s, fade in for 1s.
    # We apply CrossFadeIn effect to the text clip
    txt_clip = txt_clip.with_start(0.5).with_effects([vfx.CrossFadeIn(1.0)])
    
    # Composite
    final = CompositeVideoClip([bg_clip, txt_clip], size=size)
    return final

def create_logo_clip(logo_path, bg_path, duration=5, size=(1080, 1920)):
    bg = resize_crop(Image.open(bg_path), size)
    bg = bg.filter(ImageFilter.GaussianBlur(20))
    bg_clip = ImageClip(np.array(bg)).with_duration(duration)
    
    logo = Image.open(logo_path).convert("RGBA")
    logo_width = int(size[0] * 0.8)
    logo_ratio = logo.width / logo.height
    logo_height = int(logo_width / logo_ratio)
    logo = logo.resize((logo_width, logo_height), Image.Resampling.LANCZOS)
    
    logo_bg = Image.new('RGBA', size, (0,0,0,0))
    x = (size[0] - logo_width) // 2
    y = (size[1] - logo_height) // 2 - 100
    logo_bg.paste(logo, (x, y), logo)
    
    draw = ImageDraw.Draw(logo_bg)
    try:
        font_large = ImageFont.truetype(FONT_PATH, 70)
    except:
        font_large = ImageFont.load_default()
    
    text_str = "Tu historia nos inspira"
    bbox = draw.textbbox((0, 0), text_str, font=font_large)
    w = bbox[2] - bbox[0]
    draw.text(((size[0]-w)/2, y + logo_height + 50), text_str, font=font_large, fill="white")
    
    logo_clip = ImageClip(np.array(logo_bg)).with_duration(duration)
    # Fade in logo
    logo_clip = logo_clip.with_start(0.5).with_effects([vfx.CrossFadeIn(1.5)])
    
    return CompositeVideoClip([bg_clip, logo_clip], size=size)

def main():
    clips = []
    
    # Generate Slips
    for item in IMAGE_FILES:
        if os.path.exists(item["file"]):
            print(f"Creating clip for {item['file']}...")
            clip = create_slide_clip(item["file"], item["text"])
            
            # Transition: Fade In / Fade Out for "Fade through Black" effect.
            # This creates a transition where the clip fades in from black and fades out to black.
            # vfx.FadeIn / vfx.FadeOut
            clip = clip.with_effects([vfx.FadeIn(0.5), vfx.FadeOut(0.5)])
            clips.append(clip)
            
    # Logo Clip
    if os.path.exists(LOGO_FILE):
        bg = IMAGE_FILES[0]["file"] if os.path.exists(IMAGE_FILES[0]["file"]) else LOGO_FILE
        print("Creating Logo clip...")
        clip = create_logo_clip(LOGO_FILE, bg)
        # Fade transition
        clip = clip.with_effects([vfx.FadeIn(0.5), vfx.FadeOut(0.5)])
        clips.append(clip)

    if not clips:
        print("No clips created.")
        return

    # Concatenate
    final_video = concatenate_videoclips(clips, method="compose")
    
    # Audio
    if os.path.exists("music.mp3"):
        try:
            audio = AudioFileClip("music.mp3")
            # Loop audio manually
            if audio.duration < final_video.duration:
                 # repeat audio clip
                 repeats = int(final_video.duration / audio.duration) + 1
                 from moviepy import concatenate_audioclips # Direct import
                 audio = concatenate_audioclips([audio] * repeats)
            
            final_audio = audio.with_duration(final_video.duration)
            final_video = final_video.with_audio(final_audio)
            print("Audio added.")
        except Exception as e:
            print(f"Audio error: {e}")

    final_video.write_videofile(OUTPUT_VIDEO, fps=24)
    print(f"Done! {OUTPUT_VIDEO}")

if __name__ == "__main__":
    main()
