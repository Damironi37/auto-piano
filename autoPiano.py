import keyboard
import time
import re
import sys
import os
import threading

# ==================== ASCII ART & DESIGN ====================
def print_banner():
    banner = r"""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║    █████╗ ██╗   ██╗████████╗ ██████╗                     ║
    ║   ██╔══██╗██║   ██║╚══██╔══╝██╔═══██╗                    ║
    ║   ███████║██║   ██║   ██║   ██║   ██║                    ║
    ║   ██╔══██║██║   ██║   ██║   ██║   ██║                    ║
    ║   ██║  ██║╚██████╔╝   ██║   ╚██████╔╝                    ║
    ║   ╚═╝  ╚═╝ ╚═════╝    ╚═╝    ╚═════╝                     ║
    ║                                                          ║
    ║   ██████╗  ██╗ █████╗ ███╗   ██╗ ██████╗                 ║
    ║   ██╔══██╗██║██╔══██╗████╗  ██║██╔═══██╗                ║
    ║   ██████╔╝██║███████║██╔██╗ ██║██║   ██║                ║
    ║   ██╔═══╝ ██║██╔══██║██║╚██╗██║██║   ██║                ║
    ║   ██║     ██║██║  ██║██║ ╚████║╚██████╔╝                ║
    ║   ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝                 ║
    ║                                                          ║
    ║               🎹  Roblox Piano Simulator  🎹             ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """
    print(banner)

def print_header(title):
    print("\n" + "═" * 60)
    print(f"🎹  {title}")
    print("═" * 60)

def print_section(title):
    print(f"\n📋  {title}")
    print("─" * 40)

def print_success(message):
    print(f"✅  {message}")

def print_warning(message):
    print(f"⚠️   {message}")

def print_error(message):
    print(f"❌  {message}")

def print_info(message):
    print(f"💡  {message}")

def print_note(message):
    print(f"🎵  {message}")

def print_chord(message):
    print(f"🎶  {message}")

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

# ==================== CORE FUNCTIONALITY ====================
def convertText(notes_text):
    notes = []
    i = 0
    n = len(notes_text)

    while i < n:
        if notes_text[i] == "[":
            end_bracket = notes_text.find("]", i)  
            if end_bracket != -1: 
                chord_content = notes_text[i+1:end_bracket]
                notes.append(("chord", list(chord_content)))  
                i = end_bracket + 1
            else:
                if notes_text[i] not in [" ", "-"]:
                    notes.append(("single", notes_text[i]))
                i += 1
        elif notes_text[i] not in [" ", "-"]:  
            notes.append(("single", notes_text[i]))
            i += 1
        else:
            i += 1  
    
    return notes

def playNote(notes_type, notes_data):
    if notes_type == "chord":
        for note in notes_data:
            if note.isupper():
                keyboard.press('shift')
                keyboard.press(note.lower())
                keyboard.release(note.lower())
                keyboard.release('shift')
            else:
                keyboard.press(note)
                keyboard.release(note)
        for note in notes_data:
            keyboard.release(note)
    else:
        if notes_data.isupper():
            keyboard.press('shift')
            keyboard.press(notes_data.lower())
            keyboard.release(notes_data.lower())
            keyboard.release('shift')
        else:
            keyboard.press(notes_data)
            keyboard.release(notes_data)

# ==================== BPM TO SPEED CONVERSION ====================
def bpm_to_speed(bpm):
    """Convert BPM to seconds per note (assuming quarter notes)"""
    return 30.0 / bpm

# ==================== AUTO PLAY MODE ====================
def auto_play(sheets, bpm=100):
    speed = bpm_to_speed(bpm)
    convert_notes = convertText(sheets)
    current_index = 0
    should_exit = False
    
    print_success(f"Auto-playing {len(convert_notes)} notes")
    print_info(f"BPM: {bpm} ({speed:.3f}s per note)")
    print_info("Press [ to start auto-play")
    print_info("Press ] to stop auto-play")
    print("─" * 40)
    
    print("Waiting for [ key to start...")
    while True:
        if keyboard.is_pressed('['):
            break
        time.sleep(0.1)
    
    time.sleep(0.3)
    
    try:
        while not should_exit and current_index < len(convert_notes):
            if keyboard.is_pressed(']'):
                print_info("Auto-play stopped by user")
                break
                
            note_type, note_data = convert_notes[current_index]
            
            progress = f"[{current_index + 1}/{len(convert_notes)}]"
            if note_type == "chord":
                print_chord(f"{progress} Auto: {''.join(note_data)}")
            else:
                print_note(f"{progress} Auto: {note_data}")
            
            playNote(note_type, note_data)
            current_index += 1
            
            time.sleep(speed)
                
    except KeyboardInterrupt:
        pass
    
    if current_index >= len(convert_notes):
        print_success("Auto-play completed!")
    
    while keyboard.is_pressed('[') or keyboard.is_pressed(']'):
        time.sleep(0.1)

# ==================== MANUAL PLAY MODE ====================
def manual_play(sheets):
    convert_notes = convertText(sheets)
    current_index = 0
    should_exit = False

    print_success(f"Loaded {len(convert_notes)} notes")
    print_section("CONTROLS")
    print("• [ (right bracket) - Play next note")
    print("• ] (left bracket)  - Restart song")
    print("• M                 - Back to menu")
    print("• ESC               - Exit player")
    print("─" * 40)

    def playNext():
        nonlocal current_index
        if current_index < len(convert_notes):
            note_type, note_data = convert_notes[current_index]
            playNote(note_type, note_data)
            current_index += 1
            progress = f"[{current_index}/{len(convert_notes)}]"
            if note_type == "chord":
                print_chord(f"{progress} Chord: {''.join(note_data)}")
            else:
                print_note(f"{progress} Note: {note_data}")
        else:
            print_success("Song completed!")

    def restartSong():
        nonlocal current_index
        current_index = 0
        print_success("Song restarted from beginning")

    def backToMenu():
        nonlocal should_exit
        print_info("Returning to menu...")
        should_exit = True

    keyboard.add_hotkey('[', playNext)
    keyboard.add_hotkey(']', restartSong)
    keyboard.add_hotkey('m', backToMenu)

    try:
        while not should_exit:
            try:    
                if keyboard.is_pressed('esc'):
                    print_info("Exit requested...")
                    break
                time.sleep(0.1)
            except KeyboardInterrupt:
                break
    finally:
        keyboard.unhook_all() 
    
    return should_exit

# ==================== INPUT WITH DEBOUNCE ====================
def get_key_with_debounce(timeout=0.2):
    """Get key press with debounce to prevent double inputs"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            event = keyboard.read_event(suppress=True)
            if event.event_type == keyboard.KEY_DOWN:
                return event.name
        except:
            pass
        time.sleep(0.01)
    return None

# ==================== BPM INPUT ====================
def get_bpm_input():
    """Get BPM value from user with validation"""
    clear_screen()
    print_header("SET BPM")
    print_section("BPM SETTINGS")
    print("• Default: 100 BPM")
    print("• Range: 30-300 BPM")
    print("• Higher BPM = faster playback")
    print("─" * 40)
    
    while True:
        try:
            bpm_input = input("🎵 Enter BPM (30-300): ").strip()
            if not bpm_input:
                return 100  
            
            bpm = int(bpm_input)
            if 30 <= bpm <= 300:
                return bpm
            else:
                print_error("Please enter a value between 30 and 300")
        except ValueError:
            print_error("Please enter a valid number")
        except KeyboardInterrupt:
            return 100

# ==================== MENU INTERFACE ====================
def show_menu(sheets=None):
    options = [
        "🎵 Manual Mode (press [ ] to play notes)",
        "⚡ Auto Mode (automatic playback)",
        "📝 Enter New Notes",
        "🚪 Exit"
    ]
    
    current_selection = 0
    last_key_time = 0
    debounce_delay = 0.3  
    
    while True:
        clear_screen()
        print_banner()
        print_header("MAIN MENU")
        
        if sheets:
            print_info(f"Current notes: {sheets[:50]}{'...' if len(sheets) > 50 else ''}")
        
        print_section("SELECT MODE")
        
        for i, option in enumerate(options):
            if i == current_selection:
                print(f"➤ {option} ◀")
            else:
                print(f"   {option}")
        
        print_section("CONTROLS")
        print("• ↑/↓ - Navigate menu")
        print("• Enter - Select option")
        print("• ESC - Exit program")
        
        current_time = time.time()
        if current_time - last_key_time < debounce_delay:
            time.sleep(0.1)
            continue
            
        key = get_key_with_debounce()
        
        if key == 'up':
            last_key_time = current_time
            current_selection = (current_selection - 1) % len(options)
        elif key == 'down':
            last_key_time = current_time
            current_selection = (current_selection + 1) % len(options)
        elif key == 'enter':
            last_key_time = current_time
            if current_selection == 0:  
                if sheets:
                    clear_screen()
                    manual_play(sheets)
                    input("\nPress Enter to continue...")
                else:
                    print_warning("No notes entered! Please select 'Enter New Notes' first.")
                    time.sleep(2)
            elif current_selection == 1: 
                if sheets:
                    clear_screen()
                    bpm = get_bpm_input()
                    auto_play(sheets, bpm)
                    input("\nPress Enter to continue...")
                else:
                    print_warning("No notes entered! Please select 'Enter New Notes' first.")
                    time.sleep(2)
            elif current_selection == 2:  
                clear_screen()
                print_header("ENTER NOTES")
                print_section("INSTRUCTIONS")
                print("• Enter piano notes in a single line")
                print("• Use [abc] for chords (multiple notes at once)")
                print("• Uppercase letters = sharp notes (D = D#)")
                print("• Example: [abc] d e F [GH] I j")
                print("─" * 40)
                
                new_sheets = input("🎵 Enter the notes: ")
                if new_sheets.strip():
                    sheets = new_sheets
                    print_success("Notes saved successfully!")
                    time.sleep(1)
                else:
                    print_warning("No notes entered!")
                    time.sleep(1)
                    
            elif current_selection == 3:
                clear_screen()
                print_header("GOODBYE")
                print_success("Thank you for using AUTO PIANO!")
                print("👋  See you next time!")
                break
                
        elif key == 'esc':
            clear_screen()
            print_header("GOODBYE")
            print_success("Thank you for using AUTO PIANO!")
            print("👋  See you next time!")
            break

def main():
    sheets = None
    show_menu(sheets)

if __name__ == "__main__":
    main()