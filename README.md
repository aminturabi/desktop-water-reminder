# Desktop Companion (Water Reminder Edition)

A frameless, always-on-top character that lives in your screen's bottom-right
corner, slides in with a reminder bubble, and reacts to Yes / Snooze.

## Features

- **Idle breathing**: The character bobs up and down a few pixels on a smooth sine loop while idle.
- **Slide in from bottom-right**: The whole window animates in with an overshoot ("OutBack") easing curve.
- **Reminder notifications**: Prompts you to drink water periodically and allows you to Snooze.

## Run it

```bash
pip install PySide6
python app.py
```

## Structure

- `app.py`: The application logic containing the PySide6 UI window, animations, and reminder timers.
- `assets/character.png`: The character image displayed on the screen.

## Tweak it

- **Changing Reminder Intervals**: Edit `REMINDER_MINUTES` and `SNOOZE_MINUTES` at the top of `app.py`.
- **First Reminder Delay (e.g., 1 Hour)**: By default, the application triggers the first reminder 3 seconds after launch for preview purposes. To make the first reminder wait for a full hour before popping up, open `app.py` and modify the following line in the `__init__` constructor:
  
  *Find:*
  ```python
  QTimer.singleShot(3000, self.show_reminder)
  ```
  *Change it to:*
  ```python
  QTimer.singleShot(REMINDER_MINUTES * 60 * 1000, self.show_reminder)
  ```

## Run on Startup (Trigger on Login)

To automatically launch the desktop companion in the background whenever you log into Windows:

### Step 1: Create a Batch Script
Create a new file named `run_companion.bat` inside the project folder (`D:\desktop_companion\companion`) with the following content:
```batch
@echo off
cd /d "D:\desktop_companion\companion"
start "" pythonw.exe app.py
```
*(Note: `pythonw.exe` runs the application in the background without displaying an empty Command Prompt window).*

### Step 2: Add to Windows Startup
Choose one of the two methods below:

#### Method A: Windows Startup Folder (Recommended & Easiest)
1. Press `Win + R` on your keyboard to open the **Run** dialog.
2. Type `shell:startup` and press **Enter**. This opens the Startup folder.
3. Right-click inside the folder, select **New** -> **Shortcut**.
4. Browse and select the `run_companion.bat` file you created in Step 1.
5. Click **Next** and **Finish**. The application will now start every time you log in!

#### Method B: Task Scheduler (Advanced)
1. Search for **Task Scheduler** in the Windows Start menu and open it.
2. Click **Create Basic Task...** in the Actions panel on the right.
3. Name it `Desktop Companion` and click **Next**.
4. Select **When I log on** as the Trigger, and click **Next**.
5. Select **Start a program** as the Action, and click **Next**.
6. Set **Program/script** to `cmd.exe`.
7. Add the following to **Add arguments**: `/c "D:\desktop_companion\companion\run_companion.bat"`.
8. Click **Finish**.
