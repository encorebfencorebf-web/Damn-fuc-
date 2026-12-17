# Laporan: menambah lapisan Android ke source mod

Pemetaan folder: objects -> gameObjects

## Hasil
File Android BARU ditambahkan: 80
  + .github/workflows/autolock.yml
  + .github/workflows/build.yml
  + .github/workflows/release-action.yml
  + .github/workflows/release.yml
  + assets/shared/mobile/ActionModes/A.json
  + assets/shared/mobile/ActionModes/A_B.json
  + assets/shared/mobile/ActionModes/A_B_C.json
  + assets/shared/mobile/ActionModes/A_B_C_D_V_X_Y_Z.json
  + assets/shared/mobile/ActionModes/A_B_C_X_Y_Z.json
  + assets/shared/mobile/ActionModes/A_B_E.json
  + assets/shared/mobile/ActionModes/A_B_X_Y.json
  + assets/shared/mobile/ActionModes/B.json
  + assets/shared/mobile/ActionModes/B_C.json
  + assets/shared/mobile/ActionModes/CHARACTER_EDITOR.json
  + assets/shared/mobile/ActionModes/CHART_EDITOR.json
  + assets/shared/mobile/ActionModes/DIALOGUE_PORTRAIT.json
  + assets/shared/mobile/ActionModes/E.json
  + assets/shared/mobile/ActionModes/MENU_CHARACTER.json
  + assets/shared/mobile/ActionModes/NOTE_SPLASH_DEBUG.json
  + assets/shared/mobile/ActionModes/P.json
  + assets/shared/mobile/DPadModes/DIALOGUE_PORTRAIT.json
  + assets/shared/mobile/DPadModes/LEFT_FULL.json
  + assets/shared/mobile/DPadModes/LEFT_RIGHT.json
  + assets/shared/mobile/DPadModes/MENU_CHARACTER.json
  + assets/shared/mobile/DPadModes/NOTE_SPLASH_DEBUG.json
  + assets/shared/mobile/DPadModes/RIGHT_FULL.json
  + assets/shared/mobile/DPadModes/UP_DOWN.json
  + assets/shared/mobile/images/bg.png
  + assets/shared/mobile/images/touchpad/A.png
  + assets/shared/mobile/images/touchpad/B.png
  + assets/shared/mobile/images/touchpad/C.png
  + assets/shared/mobile/images/touchpad/D.png
  + assets/shared/mobile/images/touchpad/DOWN.png
  + assets/shared/mobile/images/touchpad/E.png
  + assets/shared/mobile/images/touchpad/F.png
  + assets/shared/mobile/images/touchpad/G.png
  + assets/shared/mobile/images/touchpad/H.png
  + assets/shared/mobile/images/touchpad/I.png
  + assets/shared/mobile/images/touchpad/J.png
  + assets/shared/mobile/images/touchpad/K.png
  + assets/shared/mobile/images/touchpad/L.png
  + assets/shared/mobile/images/touchpad/LEFT.png
  + assets/shared/mobile/images/touchpad/M.png
  + assets/shared/mobile/images/touchpad/N.png
  + assets/shared/mobile/images/touchpad/O.png
  + assets/shared/mobile/images/touchpad/P.png
  + assets/shared/mobile/images/touchpad/Q.png
  + assets/shared/mobile/images/touchpad/R.png
  + assets/shared/mobile/images/touchpad/RIGHT.png
  + assets/shared/mobile/images/touchpad/S.png
  + assets/shared/mobile/images/touchpad/T.png
  + assets/shared/mobile/images/touchpad/U.png
  + assets/shared/mobile/images/touchpad/UP.png
  + assets/shared/mobile/images/touchpad/V.png
  + assets/shared/mobile/images/touchpad/W.png
  + assets/shared/mobile/images/touchpad/X.png
  + assets/shared/mobile/images/touchpad/Y.png
  + assets/shared/mobile/images/touchpad/Z.png
  + assets/shared/mobile/images/touchpad/bg.png
  + source/backend/CrashHandler.hx
  + source/mobile/backend/MobileData.hx
  + source/mobile/backend/MobileScaleMode.hx
  + source/mobile/backend/PsychJNI.hx
  + source/mobile/backend/StorageUtil.hx
  + source/mobile/backend/TouchUtil.hx
  + source/mobile/input/MobileInputID.hx
  + source/mobile/input/MobileInputManager.hx
  + source/mobile/objects/Hitbox.hx
  + source/mobile/objects/IMobileControls.hx
  + source/mobile/objects/MobileControls.hx
  + source/mobile/objects/TouchButton.hx
  + source/mobile/objects/TouchPad.hx
  + source/mobile/options/MobileOptionsSubState.hx
  + source/mobile/substates/MobileControlSelectSubState.hx
  + source/openfl/display/Shader.hx
  + source/openfl/events/UncaughtErrorEvents.hx
  + source/openfl/utils/AssetCache.hx
  + source/openfl/utils/IAssetCache.hx
  + source/shaders/flixel/system/FlxShader.hx
  + source/states/CopyState.hx
Perubahan Android ditempel otomatis tanpa konflik: 17
  ~ source/backend/Controls.hx
  ~ source/backend/CoolUtil.hx
  ~ source/gameObjects/transitions/CustomFadeTransition.hx
  ~ source/backend/menu/MusicBeatState.hx
  ~ source/backend/menu/MusicBeatSubstate.hx
  ~ source/import.hx
  ~ source/gameObjects/ui/notes/NoteSplash.hx
  ~ source/states/options/GameplaySettingsSubState.hx
  ~ source/shaders/ColorSwap.hx
  ~ source/shaders/OverlayShader.hx
  ~ source/shaders/RGBPalette.hx
  ~ source/shaders/WiggleEffect.hx
  ~ source/states/editors/MasterEditorMenu.hx
  ~ source/substates/GameOverScreens.hx
  ~ source/substates/PauseScreens.hx
  ~ source/gameObjects/ui/customEditorUI/Prompt.hx
  ~ source/substates/ResetScoreSubState.hx
BENTROK (pakai versi mod, sisi Android belum diterapkan): 26 file
  ! source/Main.hx (3 bagian)
  ! source/backend/data/ClientPrefs.hx (1 bagian)
  ! source/backend/discord/Discord.hx (1 bagian)
  ! source/backend/Mods.hx (1 bagian)
  ! source/backend/Paths.hx (5 bagian)
  ! source/backend/data/WeekData.hx (1 bagian)
  ! source/gameObjects/ui/MusicPlayer.hx (1 bagian)
  ! source/states/options/BaseOptionsMenu.hx (3 bagian)
  ! source/states/options/ControlsSubState.hx (3 bagian)
  ! source/states/options/GraphicsSettingsSubState.hx (2 bagian)
  ! source/states/options/NoteOffsetState.hx (4 bagian)
  ! source/states/options/NotesSubState.hx (1 bagian)
  ! source/states/options/OptionsState.hx (8 bagian)
  ! source/states/options/VisualsUISubState.hx (1 bagian)
  ! source/psychlua/HScript.hx (2 bagian)
  ! source/psychlua/LuaUtils.hx (1 bagian)
  ! source/states/menus/CreditsState.hx (1 bagian)
  ! source/states/FlashingState.hx (3 bagian)
  ! source/states/menus/FreeplayState.hx (6 bagian)
  ! source/states/menus/MainMenuState.hx (3 bagian)
  ! source/states/PlayState.hx (1 bagian)
  ! source/states/menus/StoryMenuState.hx (2 bagian)
  ! source/states/menus/TitleState.hx (2 bagian)
  ! source/states/editors/CharacterEditorState.hx (2 bagian)
  ! source/states/editors/ChartingState.hx (6 bagian)
  ! source/states/editors/EditorPlayState.hx (1 bagian)
File yang dipindah mod (dicocokkan lewat nama):
  source/backend/ClientPrefs.hx -> source/backend/data/ClientPrefs.hx
  source/backend/CustomFadeTransition.hx -> source/gameObjects/transitions/CustomFadeTransition.hx
  source/backend/Discord.hx -> source/backend/discord/Discord.hx
  source/backend/MusicBeatState.hx -> source/backend/menu/MusicBeatState.hx
  source/backend/MusicBeatSubstate.hx -> source/backend/menu/MusicBeatSubstate.hx
  source/backend/WeekData.hx -> source/backend/data/WeekData.hx
  source/objects/MusicPlayer.hx -> source/gameObjects/ui/MusicPlayer.hx
  source/objects/NoteSplash.hx -> source/gameObjects/ui/notes/NoteSplash.hx
  source/options/BaseOptionsMenu.hx -> source/states/options/BaseOptionsMenu.hx
  source/options/ControlsSubState.hx -> source/states/options/ControlsSubState.hx
  source/options/GameplaySettingsSubState.hx -> source/states/options/GameplaySettingsSubState.hx
  source/options/GraphicsSettingsSubState.hx -> source/states/options/GraphicsSettingsSubState.hx
  source/options/NoteOffsetState.hx -> source/states/options/NoteOffsetState.hx
  source/options/NotesSubState.hx -> source/states/options/NotesSubState.hx
  source/options/OptionsState.hx -> source/states/options/OptionsState.hx
  source/options/VisualsUISubState.hx -> source/states/options/VisualsUISubState.hx
  source/states/CreditsState.hx -> source/states/menus/CreditsState.hx
  source/states/FreeplayState.hx -> source/states/menus/FreeplayState.hx
  source/states/MainMenuState.hx -> source/states/menus/MainMenuState.hx
  source/states/StoryMenuState.hx -> source/states/menus/StoryMenuState.hx
  source/states/TitleState.hx -> source/states/menus/TitleState.hx
  source/substates/GameOverSubstate.hx -> source/substates/GameOverScreens.hx
  source/substates/PauseSubState.hx -> source/substates/PauseScreens.hx
  source/substates/Prompt.hx -> source/gameObjects/ui/customEditorUI/Prompt.hx
Tidak ada padanan di mod (dilewati): .github/workflows/main.yml, source/backend/Achievements.hx, source/cutscenes/DialogueBox.hx, source/cutscenes/DialogueBoxPsych.hx, source/debug/FPSCounter.hx, source/flixel/addons/ui/FlxInputText.hx, source/flixel/addons/ui/FlxUIDropDownMenu.hx, source/options/ModSettingsSubState.hx, source/psychlua/CustomSubstate.hx, source/psychlua/ExtraFunctions.hx, source/psychlua/FunkinLua.hx, source/psychlua/ShaderFunctions.hx, source/states/AchievementsMenuState.hx, source/states/ModsMenuState.hx, source/states/OutdatedState.hx, source/states/editors/DialogueCharacterEditorState.hx, source/states/editors/DialogueEditorState.hx, source/states/editors/MenuCharacterEditorState.hx, source/states/editors/NoteSplashDebugState.hx, source/states/editors/WeekEditorState.hx, source/substates/GameplayChangersSubstate.hx
Diedit dengan aturan pasti (bukan merge baris): Project.xml, hmm.json  [lime & hxcpp diganti fork Android, bagian Android ditambahkan]
Kelas Windows dibungkus #if windows + kerangka kosong untuk Android: AppIcon.hx, CppAPI.hx, PlatformUtil.hx, Transparency.hx, WindowsSystem.hx
Pemeriksaan Main.hx (baris yang terkait Android):
    17  import mobile.backend.MobileScaleMode;
    19  #if COPYSTATE_ALLOWED
    20  import states.CopyState;
    21  #end
    23  #if linux
    30  #end
    62  	public function new()
    67  		StorageUtil.requestPermissions();
    69  		Sys.setCwd(StorageUtil.getStorageDirectory());
   120  		var game:FlxGame = new FlxGame(gameWidth, gameHeight, Init, #if (flixel < "5.0.0") zoom, #end framerate, fra
   122  		addChild(game);
   152  		FlxG.android.preventDefaultKeys = [BACK];
   156  		LimeSystem.allowScreenTimeout = ClientPrefs.data.screensaver;
   157  		FlxG.scaleMode = new MobileScaleMode();
Perbaikan pasti Main.hx / Paths.hx:
  source/backend/Paths.hx: Paths.getPath library "mobile": ditambahkan
Bentrok yang digabung otomatis (dua-duanya dipakai): 13 bagian
Perubahan Android kecil diterapkan lewat pencocokan baris: 32 (12 di antaranya LOKASI PERKIRAAN, cek mobile_applied.txt)
Dilewati karena mod tidak punya Lua (FunkinLua.hx tidak ada): source/mobile/psychlua/Functions.hx
Import disesuaikan otomatis: 3
  source/mobile/options/MobileOptionsSubState.hx: options.BaseOptionsMenu -> states.options.BaseOptionsMenu
  source/mobile/options/MobileOptionsSubState.hx: options.Option -> gameObjects.ui.Option
  source/states/CopyState.hx: states.TitleState -> states.menus.TitleState
File khusus Windows di mod (harus dimatikan untuk Android, bungkus #if windows):
  source/backend/windows/AppIcon.hx
  source/backend/windows/CppAPI.hx
  source/backend/windows/PlatformUtil.hx
  source/backend/windows/Transparency.hx
  source/backend/windows/WindowsData.hx
  source/backend/windows/WindowsSystem.hx
Kode di luar folder windows yang memakai kelas Windows (bungkus dengan #if windows):
  Init.hx:27  AppIcon.changeIcon("newIcon");
  Init.hx:57  backend.windows.CppAPI.darkMode();
  gameObjects/stages/VaultRoom.hx:232  AppIcon.changeIcon("blessIcon");
  gameObjects/stages/VaultRoom.hx:233  CppAPI.lightMode();
  gameObjects/stages/VaultRoom.hx:277  AppIcon.changeIcon("newIcon");
  gameObjects/stages/VaultRoom.hx:278  CppAPI.darkMode();
  gameObjects/ui/customEditorUI/Events.hx:25  ['Meta Event', 'Handles 4th wall breaking elements!\n\nValue 1: Meta Value\nValue 2: Meta 
  modcharting/ModchartEditorState.hx:302  AppIcon.changeIcon("debugicon");
  states/PlayState.hx:521  AppIcon.changeIcon("legacyIcon");
  states/PlayState.hx:523  AppIcon.changeIcon("glitchIcon");
  states/PlayState.hx:525  AppIcon.changeIcon("newIcon");
  states/PlayState.hx:4392  CppAPI.shakeWindows(Std.parseInt(triggerInfo[0]), Std.parseInt(triggerInfo[1]));
  states/PlayState.hx:4398  Transparency.getWindowsTransparent();
  states/PlayState.hx:4400  Transparency.getWindowsbackward();
  states/PlayState.hx:4406  CppAPI.hideWindows();
  states/PlayState.hx:4408  CppAPI.restoreWindows();
  states/PlayState.hx:5718  Transparency.getWindowsbackward();
  states/editors/CharacterEditorState.hx:78  AppIcon.changeIcon("debugicon");
  states/editors/ChartingState.hx:172  AppIcon.changeIcon("debugicon");
  states/editors/MasterEditorMenu.hx:28  AppIcon.changeIcon("debugicon");
  states/menus/FreeplayState.hx:503  AppIcon.changeIcon("newIcon");
  states/menus/FreeplayState.hx:571  AppIcon.changeIcon("legacyIcon");
  states/menus/GeneralMenu.hx:61  AppIcon.changeIcon("newIcon");
  states/menus/MainMenuState.hx:127  AppIcon.changeIcon("newIcon");
  states/menus/SuperDuperMegaSecretTitleScreen.hx:197  AppIcon.changeIcon("newIcon");
  states/menus/SuperDuperMegaSecretTitleScreen.hx:211  backend.windows.CppAPI.darkMode();
  states/menus/TitleState.hx:200  AppIcon.changeIcon("newIcon");
  states/menus/TitleState.hx:214  backend.windows.CppAPI.darkMode();
  states/menus/legacy/LegacyMenuState.hx:150  AppIcon.changeIcon("legacyIcon");
  states/options/VisualsUISubState.hx:93  var option:Option = new Option('Health Bar Transparency',

Folder assets/, mods/, art/ TIDAK disalin ke mod-android (hemat tempat). Tetap ada di mod-pc.
Pengingat: gambar/aset tombol (folder "mobile" di port) harus ikut tersalin. Cek bagian "File Android BARU".