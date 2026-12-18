import flixel.input.keyboard.FlxKey;
import flixel.system.FlxAssets;
import flixel.FlxState;
import openfl.Lib;

/**
	This is the initialization class. if you ever want to set anything before the game starts or call anything then this is probably your best bet.
**/
class Init extends FlxState
{
	public static var muteKeys:Array<FlxKey> = [FlxKey.ZERO];
	public static var volumeDownKeys:Array<FlxKey> = [FlxKey.NUMPADMINUS, FlxKey.MINUS];
	public static var volumeUpKeys:Array<FlxKey> = [FlxKey.NUMPADPLUS, FlxKey.PLUS];

	// jalankan satu langkah, catat hasilnya, jangan sampai satu error menghentikan semuanya
	static function step(name:String, fn:Void->Void):Void
	{
		backend.FileLog.write('INIT: ' + name + ' ...');
		try
		{
			fn();
			backend.FileLog.write('INIT: ' + name + ' ok');
		}
		catch (e:Dynamic)
		{
			backend.FileLog.write('INIT ERROR [' + name + ']: ' + Std.string(e));
			for (item in haxe.CallStack.exceptionStack(true))
				backend.FileLog.write('    ' + Std.string(item));
		}
	}

	public override function create()
	{
		trace('Initializating...');

		super.create();

		step('loadDefaultKeys', function() ClientPrefs.loadDefaultKeys());
		step('save.bind', function() FlxG.save.bind('funkin', CoolUtil.getSavePath()));
		step('loadPrefs', function() ClientPrefs.loadPrefs());
		step('Highscore.load', function() Highscore.load());
		step('GameData.lockinIt', function() GameData.lockinIt());
		step('GameData.loadShit', function() GameData.loadShit());
		step('AppIcon', function() AppIcon.changeIcon("newIcon"));
		step('createCoreFile', function() CoolUtil.createCoreFile());

		step('weekCompleted', function()
		{
			if (FlxG.save.data.weekCompleted != null)
				StoryMenuState.weekCompleted = FlxG.save.data.weekCompleted;
		});

		#if cpp
		step('gc', function()
		{
			cpp.NativeGc.enable(true);
			cpp.NativeGc.run(true);
		});
		#end

		step('sound keys', function()
		{
			FlxG.sound.muteKeys = muteKeys;
			FlxG.sound.volumeDownKeys = volumeDownKeys;
			FlxG.sound.volumeUpKeys = volumeUpKeys;
		});

		step('timestep/keys', function()
		{
			FlxG.fixedTimestep = false;
			FlxG.game.focusLostFramerate = 60;
			FlxG.keys.preventDefaultKeys = [TAB];
		});

		step('soundTray', function()
		{
			if (FlxG.sound.soundTray != null)
				FlxG.sound.soundTray.silent = true; // removes that annoying "BEEP" sound when you change the volume
			else
				backend.FileLog.write('INIT: soundTray adalah null (dilewati)');
		});

		#if DISCORD_ALLOWED
		step('discord', function() DiscordClient.prepare());
		#end

		FlxG.mouse.visible = true;

		#if windows
		step('darkMode', function() backend.windows.CppAPI.darkMode());
		#end

		// fixes shaders acting weird when resizing the screen
		step('resize hook', function()
		{
			final resetSpriteCache = function(sprite:openfl.display.Sprite)
			{
				@:privateAccess
				{
					sprite.__cacheBitmap = null;
					sprite.__cacheBitmapData = null;
				}
			}

			FlxG.signals.gameResized.add((w, h) ->
			{
				if (FlxG.cameras != null)
					for (cam in FlxG.cameras.list)
						if (cam != null && cam.filters != null)
							resetSpriteCache(cam.flashSprite);

				if (FlxG.game != null)
					resetSpriteCache(FlxG.game);
			});
		});

		#if linux
		var icon = lime.graphics.Image.fromFile("icon.png");
		Lib.current.stage.window.setIcon(icon);
		#end

		step('autoPause', function()
		{
			FlxG.autoPause = (ClientPrefs.data != null) ? ClientPrefs.data.autoPause : true;
		});
		FlxG.mouse.visible = true;

		var curState:Class<FlxState> = Main.initialState;
		var isCopy:Bool = false;

		if (!GameData.hasSeenWarning)
			curState = FlashingState;

		#if COPYSTATE_ALLOWED
		// assets belum ada di penyimpanan -> salin dulu
		if (!sys.FileSystem.exists('assets'))
		{
			backend.FileLog.write('INIT: folder assets tidak ada, menuju CopyState');
			curState = states.CopyState;
			isCopy = true;
		}
		#end

		backend.FileLog.write('INIT: selesai, pindah ke ' + Type.getClassName(curState));
		trace('Initialization complete, switching to ${Type.getClassName(curState)}');

		try
		{
			if (!isCopy && FlxG.random.bool(8))
				FlxG.switchState(new states.menus.SuperDuperMegaSecretTitleScreen());
			else
				FlxG.switchState(Type.createInstance(curState, []));
		}
		catch (e:Dynamic)
		{
			backend.FileLog.write('INIT ERROR [switchState]: ' + Std.string(e));
			for (item in haxe.CallStack.exceptionStack(true))
				backend.FileLog.write('    ' + Std.string(item));
		}
	}
}
