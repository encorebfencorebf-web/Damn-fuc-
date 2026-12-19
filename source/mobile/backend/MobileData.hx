package mobile.backend;

import haxe.ds.Map;
import haxe.Json;
import haxe.io.Path;
import openfl.utils.Assets;
import flixel.util.FlxSave;

/**
 * ...
 * @author: Karim Akra
 */
class MobileData
{
	public static var actionModes:Map<String, TouchButtonsData> = new Map();
	public static var dpadModes:Map<String, TouchButtonsData> = new Map();
	public static var extraActions:Map<String, ExtraActions> = new Map();

	public static var mode(get, set):Int;
	public static var forcedMode:Null<Int>;
	public static var save:FlxSave;

	static var initialized:Bool = false;

	// ukuran satu tombol (px) untuk tata letak bawaan
	static inline var S:Int = 132;

	public static function ensureInit():Void
	{
		if (!initialized || save == null)
			init();
	}

	public static function init()
	{
		initialized = true;

		if (save == null)
		{
			save = new FlxSave();
			save.bind('MobileControls', CoolUtil.getSavePath());
		}

		actionModes = new Map();
		dpadModes = new Map();

		// 1. cara asli
		try
		{
			readDirectory(Paths.getSharedPath('mobile/DPadModes'), dpadModes);
			readDirectory(Paths.getSharedPath('mobile/ActionModes'), actionModes);
			#if MODS_ALLOWED
			for (folder in Mods.directoriesWithFile(Paths.getSharedPath(), 'mobile/'))
			{
				readDirectory(Path.join([folder, 'DPadModes']), dpadModes);
				readDirectory(Path.join([folder, 'ActionModes']), actionModes);
			}
			#end
		}
		catch (e:Dynamic)
		{
			trace('MobileData: readDirectory gagal: ' + Std.string(e));
		}

		// 2. cadangan: pindai semua asset JSON di library mana pun
		readFromAssetList();

		trace('MobileData: dpadModes=' + [for (k in dpadModes.keys()) k].join(',') + ' | actionModes=' + [for (k in actionModes.keys()) k].join(','));

		extraActions = new Map();
		for (data in ExtraActions.createAll())
			extraActions.set(data.getName(), data);
	}

	static function readFromAssetList():Void
	{
		try
		{
			for (path in Assets.list())
			{
				if (Path.extension(path) != 'json')
					continue;

				var isDPad:Bool = path.indexOf('mobile/DPadModes/') != -1;
				var isAction:Bool = path.indexOf('mobile/ActionModes/') != -1;
				if (!isDPad && !isAction)
					continue;

				var key:String = Path.withoutDirectory(Path.withoutExtension(path));
				var map = isDPad ? dpadModes : actionModes;
				if (map.exists(key))
					continue;

				try
				{
					var json:TouchButtonsData = cast Json.parse(Assets.getText(path));
					map.set(key, json);
				}
				catch (e:Dynamic) {}
			}
		}
		catch (e:Dynamic) {}
	}

	/** Ambil mode D-Pad; kalau tidak ada di assets, buat tata letak bawaan. */
	public static function getDPad(name:String):Null<TouchButtonsData>
	{
		ensureInit();
		if (dpadModes.exists(name))
			return dpadModes.get(name);

		var built = buildDPad(name);
		if (built != null)
		{
			dpadModes.set(name, built);
			trace('MobileData: memakai tata letak bawaan untuk dpad "' + name + '"');
		}
		return built;
	}

	/** Ambil mode tombol aksi; kalau tidak ada di assets, buat tata letak bawaan. */
	public static function getAction(name:String):Null<TouchButtonsData>
	{
		ensureInit();
		if (actionModes.exists(name))
			return actionModes.get(name);

		var built = buildAction(name);
		if (built != null)
		{
			actionModes.set(name, built);
			trace('MobileData: memakai tata letak bawaan untuk action "' + name + '"');
		}
		return built;
	}

	static function btn(button:String, graphic:String, x:Float, y:Float):ButtonsData
	{
		return {
			button: button,
			graphic: graphic,
			x: x,
			y: y,
			color: '0xFFFFFF'
		};
	}

	static function buildDPad(name:String):Null<TouchButtonsData>
	{
		var W:Float = FlxG.width;
		var H:Float = FlxG.height;
		var list:Array<ButtonsData> = [];

		switch (name)
		{
			case 'LEFT_FULL' | 'RIGHT_FULL':
				var x0:Float = (name == 'LEFT_FULL') ? 0 : W - 339;
				list.push(btn('buttonUp', 'up', x0 + 105, H - 348));
				list.push(btn('buttonLeft', 'left', x0, H - 243));
				list.push(btn('buttonRight', 'right', x0 + 207, H - 243));
				list.push(btn('buttonDown', 'down', x0 + 105, H - 135));
			case 'UP_DOWN':
				list.push(btn('buttonUp', 'up', 0, H - 270));
				list.push(btn('buttonDown', 'down', 0, H - 135));
			case 'LEFT_RIGHT':
				list.push(btn('buttonLeft', 'left', 0, H - 135));
				list.push(btn('buttonRight', 'right', S + 15, H - 135));
			default:
				return null;
		}
		return {buttons: list};
	}

	static function buildAction(name:String):Null<TouchButtonsData>
	{
		var W:Float = FlxG.width;
		var H:Float = FlxG.height;
		var parts:Array<String> = name.split('_');
		var list:Array<ButtonsData> = [];

		// hanya huruf tunggal A-Z yang dikenali
		for (p in parts)
			if (p.length != 1 || p.toUpperCase() < 'A' || p.toUpperCase() > 'Z')
				return null;

		var n:Int = parts.length;
		var cols:Int = (n == 4) ? 2 : n;

		for (i in 0...n)
		{
			var letter:String = parts[i].toUpperCase();
			var col:Int = i % cols;
			var row:Int = Std.int(i / cols);
			var x:Float = W - S * (col + 1);
			var y:Float = H - 135 - row * 135;
			list.push(btn('button' + letter, letter.toLowerCase(), x, y));
		}
		return {buttons: list};
	}

	public static function setTouchPadCustom(touchPad:TouchPad):Void
	{
		ensureInit();
		if (save.data.buttons == null)
		{
			save.data.buttons = new Array();
			for (buttons in touchPad)
				save.data.buttons.push(FlxPoint.get(buttons.x, buttons.y));
		}
		else
		{
			var tempCount:Int = 0;
			for (buttons in touchPad)
			{
				save.data.buttons[tempCount] = FlxPoint.get(buttons.x, buttons.y);
				tempCount++;
			}
		}

		save.flush();
	}

	public static function getTouchPadCustom(touchPad:TouchPad):TouchPad
	{
		ensureInit();
		var tempCount:Int = 0;

		if (save.data.buttons == null)
			return touchPad;

		for (buttons in touchPad)
		{
			if (save.data.buttons[tempCount] != null)
			{
				buttons.x = save.data.buttons[tempCount].x;
				buttons.y = save.data.buttons[tempCount].y;
			}
			tempCount++;
		}

		return touchPad;
	}

	public static function setButtonsColors(buttonsInstance:Dynamic):Dynamic
	{
		// Dynamic Controls Color
		var data:Dynamic;
		if (ClientPrefs.data.dynamicColors)
			data = ClientPrefs.data;
		else
			data = ClientPrefs.defaultData;

		for (i => button in [
			buttonsInstance.buttonLeft,
			buttonsInstance.buttonDown,
			buttonsInstance.buttonUp,
			buttonsInstance.buttonRight])
		{
			button.color = data.arrowRGB[i][0];
			button.label.color = data.arrowRGB[i][0];
			button.label.updateColorTransform();
		}

		return buttonsInstance;
	}

	public static function readDirectory(folder:String, map:Dynamic)
	{
		folder = folder.contains(':') ? folder.split(':')[1] : folder;

		#if MODS_ALLOWED if (FileSystem.exists(folder)) #end
		for (file in Paths.readDirectory(folder))
		{
			var fileWithNoLib:String = file.contains(':') ? file.split(':')[1] : file;
			if (Path.extension(fileWithNoLib) == 'json')
			{
				file = Path.join([folder, Path.withoutDirectory(file)]);
				var str = #if MODS_ALLOWED File.getContent(file) #else Assets.getText(file) #end;
				var json:TouchButtonsData = cast Json.parse(str);
				var mapKey:String = Path.withoutDirectory(Path.withoutExtension(fileWithNoLib));
				map.set(mapKey, json);
			}
		}
	}

	static function set_mode(mode:Int = 3)
	{
		ensureInit();
		save.data.mobileControlsMode = mode;
		save.flush();
		return mode;
	}

	static function get_mode():Int
	{
		if (forcedMode != null)
			return forcedMode;

		ensureInit();

		if (save.data.mobileControlsMode == null)
		{
			save.data.mobileControlsMode = 3;
			save.flush();
		}

		return save.data.mobileControlsMode;
	}
}

typedef TouchButtonsData =
{
	buttons:Array<ButtonsData>
}

typedef ButtonsData =
{
	button:String, // what TouchButton should be used, must be a valid TouchButton var from TouchPad as a string.
	graphic:String, // the graphic of the button, usually can be located in the TouchPad xml .
	x:Float, // the button's X position on screen.
	y:Float, // the button's Y position on screen.
	color:String // the button color, default color is white.
}

enum ExtraActions
{
	SINGLE;
	DOUBLE;
	NONE;
}
