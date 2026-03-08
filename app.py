# Hackathon project: Real Life NPC Vision
# Build a Python program that:
# 1. Opens the webcam of phone using OpenCV
# 2. Uses YOLOv8 to detect people in the frame
# 3. When a person is detected, generate a funny RPG NPC description using the OpenAI API
# 4. The description should include:
#    Name (Like "Gladwyn the Grimacing Goblin" or "Kevin from Calculus")
#    Quest (like "Collect 10 rare herbs from the enchanted forest" or "Help me solve this math problem") (it should match the name)
#    Reward (like +10 XP or a rare item) (ex reward: "A magical sword that grants +10 strength" or "An A+ on tomorrow's test", it should match the quest description)
# 5. Draw a green bounding box around the detected person
# 6. Display the NPC text above their head on the video feed
# 7. Regenerate NPC text every 10 seconds




# open webcam using opencv
from utils import open_ai_generation
from npc_data import generate_npc
import random
import cv2
from ultralytics import YOLO
import sys
import time 
from playsound import playsound
import re
import subprocess
import pygame
import numpy as np



with open(f'prompt.txt', 'r') as file:
    prompt = file.read()

model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture(1, cv2.CAP_AVFOUNDATION)
pygame.mixer.init()

time.sleep(2)

if not cap.isOpened():
    print("Camera failed to open")
    exit()
else:
    print("Camera opened successfully")

begin_sound = pygame.mixer.Sound("sound_effects/begin.wav")
end_sound = pygame.mixer.Sound("sound_effects/complete.mp3")

begin_tts = pygame.mixer.Sound("sound_effects/begin_tts.mp3")
end_tts = pygame.mixer.Sound("sound_effects/complete_tts.mp3")


begin_sound.set_volume(0.35)
end_sound.set_volume(0.15)

quest_active = False
quest_completed = False
current_npc = None

lenient_detection = False

quest_complete_time = 0
cooldown_time = 2.5  # seconds
cooldown_active = False

current_xp = 0
max_xp = 100

current_knowledge = 0
current_strength = 0
current_energy = 0
max_stat = 100

def draw_glow(frame, x1, y1, x2, y2, color):
    for i in range(6):
        thickness = 2 + i * 2
        alpha = 0.15

        overlay = frame.copy()
        cv2.rectangle(overlay, (x1-i*3, y1-i*3), (x2+i*3, y2+i*3), color, thickness)

        cv2.addWeighted(overlay, alpha, frame, 1-alpha, 0, frame)

def draw_speech_bubble(frame, x, y, text):
    """Draw a speech bubble above the NPC's head"""
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 1.0
    thickness = 2
    padding = 20
    
    # Get text size
    (tw, th), _ = cv2.getTextSize(text, font, font_scale, thickness)
    bubble_width = tw + padding * 2
    bubble_height = th + padding * 2
    
    # Position bubble above NPC head with some offset
    bubble_x = x - bubble_width // 2
    bubble_y = y - bubble_height - 40
    
    # Draw bubble body
    cv2.rectangle(frame, (bubble_x, bubble_y), (bubble_x + bubble_width, bubble_y + bubble_height), (200, 200, 200), -1)
    cv2.rectangle(frame, (bubble_x, bubble_y), (bubble_x + bubble_width, bubble_y + bubble_height), (0, 0, 0), 2)
    
    # Draw pointer triangle to NPC mouth
    pointer_base_x = x
    pointer_base_y = y
    pointer_left_x = x - 20
    pointer_left_y = bubble_y + bubble_height
    pointer_right_x = x + 20
    pointer_right_y = bubble_y + bubble_height
    
    pts = np.array([[pointer_base_x, pointer_base_y], [pointer_left_x, pointer_left_y], [pointer_right_x, pointer_right_y]], np.int32)
    cv2.fillPoly(frame, [pts], (200, 200, 200))
    cv2.polylines(frame, [pts], True, (0, 0, 0), 2)
    
    # Draw text
    text_x = bubble_x + padding
    text_y = bubble_y + th + padding - 2
    cv2.putText(frame, text, (text_x, text_y), font, font_scale, (0, 0, 0), thickness, cv2.LINE_AA)

def draw_popup(frame, text_lines):
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.9
    thickness = 2
    padding = 30
    line_spacing = 18

    # Colors
    panel_color = (40, 30, 20)       # dark RPG background
    gold = (0,215,255)           # gold border
    gold_text = (0,200,255)      # gold text
    body_text = (200,200,200)    # light gray text

    # Measure text
    max_width = 0
    total_height = 0
    sizes = []

    for i, line in enumerate(text_lines):
        # First line uses scale 1.1, others use 0.9
        scale = 1.1 if i == 0 else font_scale
        (w, h), _ = cv2.getTextSize(line, font, scale, thickness)
        sizes.append((w, h))
        max_width = max(max_width, w)
        total_height += h + line_spacing

    total_height -= line_spacing

    # Box position
    x1, y1 = 50, 50
    x2 = x1 + max_width + padding * 2
    y2 = y1 + total_height + padding * 2

    # Shadow
    cv2.rectangle(frame, (x1+8, y1+8), (x2+8, y2+8), (0,0,0), -1)

    # Main black panel
    cv2.rectangle(frame, (x1,y1), (x2,y2), panel_color, -1)

    # Thick gold border
    cv2.rectangle(frame, (x1,y1), (x2,y2), gold, 4)

    # Inner gold border
    cv2.rectangle(frame, (x1+6,y1+6), (x2-6,y2-6), gold, 1)

    # Draw text
    y = y1 + padding + sizes[0][1]

    for i, line in enumerate(text_lines):

        # First line = title (gold)
        if i == 0:
            color = gold_text
            scale = 1.1
        else:
            color = body_text
            scale = font_scale

        # text shadow
        cv2.putText(frame, line, (x1+padding+2, y+2),
                    font, scale, (0,0,0), thickness+1, cv2.LINE_AA)

        # main text
        cv2.putText(frame, line, (x1+padding, y),
                    font, scale, color, thickness, cv2.LINE_AA)

        y += sizes[i][1] + line_spacing

def draw_stats_bars(frame):
    # make bars twice as large and with medieval styling
    bar_width = 400
    bar_height = 40
    x = frame.shape[1] - bar_width - 20  # top right
    y = 20

    stats = [
        ("XP", current_xp, max_xp),
        ("Knowledge", current_knowledge, max_stat),
        ("Strength", current_strength, max_stat),
        ("Energy", current_energy, max_stat),
    ]

    # font for medieval look
    stat_font = cv2.FONT_HERSHEY_PLAIN
    font_scale = 1.3
    thickness = 2

    for name, val, max_val in stats:
        # outer gold border
        cv2.rectangle(frame, (x, y), (x + bar_width, y + bar_height), (0, 215, 255), -1)
        # inner gradient effect: lighter top, darker bottom
        grad_height = 4
        cv2.rectangle(frame, (x+1, y+1), (x + bar_width-1, y + grad_height), (0, 235, 255), -1)
        cv2.rectangle(frame, (x+1, y + bar_height - grad_height), (x + bar_width-1, y + bar_height-1), (0, 195, 225), -1)
        # center black fill
        cv2.rectangle(frame, (x+3, y+3), (x + bar_width-3, y + bar_height-3), (0, 0, 0), -1)

        # Filled portion (green) inside black area
        fill_width = int((bar_width - 6) * (val / max_val)) if max_val else 0
        if fill_width > 0:
            cv2.rectangle(frame, (x+3, y+3), (x+3 + fill_width, y + bar_height-3), (0, 255, 0), -1)

        # Text in white medieval font, centered vertically
        text = f"{name}: {val}/{max_val}"
        (tw, th), _ = cv2.getTextSize(text, stat_font, font_scale, thickness)
        tx = x + (bar_width - tw) // 2
        ty = y + (bar_height + th) // 2 - 4
        cv2.putText(frame, text, (tx, ty), stat_font, font_scale, (255, 255, 255), thickness, cv2.LINE_AA)

        # move down with equal spacing
        y += bar_height + 20
        
def detect_people(frame):
    global current_npc, lenient_detection

    found_person = False
    boxes = []

    h, w, _ = frame.shape

    results = model.track(frame, persist=True, verbose=False)

    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])

            if cls != 0:
                continue

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            box_w = x2 - x1
            box_h = y2 - y1
            area = box_w * box_h

            # STRICT detection (first contact)
            if not lenient_detection:

                if area < 120000:
                    continue

                aspect_ratio = box_h / max(box_w, 1)
                if aspect_ratio < 0.9:
                    continue

                head_y = y1 + int(box_h * 0.2)
                if head_y > h * 0.75:
                    continue

            # LENIENT detection (after NPC locked)
            else:
                if area < 60000:
                    continue

            boxes.append((x1, y1, x2, y2))

            # Rarity color
            color = (0,255,0)

            if current_npc is not None:
                rarity = current_npc.get("rarity","").lower()

                if rarity == "common":
                    color = (0,215,215)
                elif rarity == "uncommon":
                    color = (0,165,255)
                elif rarity == "rare":
                    color = (0,0,255)
                elif rarity == "epic":
                    color = (0,255,0)
                elif rarity == "legendary":
                    color = (255,0,255)

            draw_glow(frame, x1, y1, x2, y2, color)

            cv2.rectangle(frame,(x1,y1),(x2,y2),color,2)

            cv2.putText(frame,"NPC",(x1,y1-10),
                        cv2.FONT_HERSHEY_SIMPLEX,0.6,color,2)

            found_person = True

    return boxes, found_person

while True:
    ret, frame = cap.read()
    if not ret:
        break

    if not cooldown_active:
        person_boxes, found_person = detect_people(frame)
    else:
        found_person = False

    # Start quest when person appears
    if found_person and not quest_active and not quest_completed:        
        quest_active = True
        lenient_detection = True
        current_npc = generate_npc()

        begin_sound.play()
        begin_tts.play()
        


    # Show active quest
    if quest_active and not quest_completed:
        draw_popup(frame,[
            f"{current_npc['rarity']} NPC: {current_npc['name']}",
            f"Quest: {current_npc['quest']}",
            f"Difficulty: {current_npc['difficulty']}",
            f"Reward: {current_npc['reward']}",
            "Press C to complete quest"
        ])
        # Draw speech bubble above first detected person
        if person_boxes:
            x1, y1, x2, y2 = person_boxes[0]
            mouth_x = (x1 + x2) // 2
            mouth_y = y1
            draw_speech_bubble(frame, mouth_x, mouth_y, current_npc['speech_bubble'])

    # Show completion screen
    if quest_completed:
        draw_popup(frame,[
            "QUEST COMPLETE",
            f"Reward Earned: {current_npc['reward']}",
            "Find another NPC..."
        ])

    draw_stats_bars(frame)

    cv2.imshow("Person Detection", frame)

    key = cv2.waitKey(1) & 0xFF

    # Complete quest
    if key == ord("c") and quest_active:
        end_sound.play()
        end_tts.play()

        quest_completed = True
        quest_active = False
        lenient_detection = False

        cooldown_active = True
        quest_complete_time = time.time()
        
        # Add XP, knowledge, strength, and energy based on reward text
        reward = current_npc['reward']
        if 'XP' in reward:
            match = re.search(r'\+(\d+) XP', reward)
            if match:
                xp_gain = int(match.group(1))
                current_xp += xp_gain
                if current_xp > max_xp:
                    current_xp = max_xp  # cap at max
        if 'Knowledge' in reward:
            match = re.search(r'\+(\d+)\s+Knowledge', reward)
            if match:
                know_gain = int(match.group(1))
                current_knowledge += know_gain
                if current_knowledge > max_stat:
                    current_knowledge = max_stat
        if 'Strength' in reward:
            match = re.search(r'\+(\d+)\s+Strength', reward)
            if match:
                str_gain = int(match.group(1))
                current_strength += str_gain
                if current_strength > max_stat:
                    current_strength = max_stat
        if 'Energy' in reward:
            match = re.search(r'\+(\d+)\s+Energy', reward)
            if match:
                eng_gain = int(match.group(1))
                current_energy += eng_gain
                if current_energy > max_stat:
                    current_energy = max_stat

    if cooldown_active:
        if time.time() - quest_complete_time > cooldown_time:
            cooldown_active = False
            quest_completed = False
            current_npc = None
            
    if key == ord("q"):
        break


cap.release()
cv2.destroyAllWindows()