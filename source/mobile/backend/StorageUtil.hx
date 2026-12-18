package mobile.backend;

import sys.io.Process;

import lime.system.System as LimeSystem;
import haxe.io.Path;
import haxe.Exception;

/**
 * A storage class for mobile.
 * @author Karim Akra and Lily Ross (mcagabe19)
 */
class StorageUtil
{
	#if sys
	// root directory, used for handling the saved storage type and path
	public static final rootDir:String = LimeSystem.applicationStorageDirectory;

	// konstanta String biasa (bukan di dalam enum abstract)
	public static final forcedPath:String = '/storage/emulated/0/';
	public static final packageNameLocal:String = 'com.demolitiondon96.funkinavi';
	public static final fileLocal:String = 'Funkin.avi';

	public static function getStorageDirectory(?force:Bool = false):String
	{
		var daPath:String = '';
		#if android
		// selalu pakai EXTERNAL: /storage/emulated/0/Funkin.avi/
		var curStorageType:String = 'EXTERNAL';
		daPath = force ? StorageType.fromStrForce(curStorageType) : StorageType.fromStr(curStorageType);
		if (daPath == null || daPath == '')
			daPath = forcedPath + fileLocal;
		daPath = Path.addTrailingSlash(daPath);
		#elseif ios
		daPath = LimeSystem.documentsDirectory;
		#else
		daPath = Sys.getCwd();
		#end

		return daPath;
	}

	public static function saveContent(fileName:String, fileData:String, ?alert:Bool = true):Void
	{
		try
		{
			if (!FileSystem.exists('saves'))
				FileSystem.createDirectory('saves');

			File.saveContent('saves/$fileName', fileData);
			if (alert)
				CoolUtil.showPopUp('$fileName has been saved.', "Success!");
		}
		catch (e:Exception)
		{
			if (alert)
				CoolUtil.showPopUp('$fileName couldn\'t be saved.\n(${e.message})', "Error!");
			else
				trace('$fileName couldn\'t be saved. (${e.message})');
		}
	}

	#if android
	public static function requestPermissions():Void
	{
		if (AndroidVersion.SDK_INT >= AndroidVersionCode.TIRAMISU)
			AndroidPermissions.requestPermissions(['READ_MEDIA_IMAGES', 'READ_MEDIA_VIDEO', 'READ_MEDIA_AUDIO']);
		else
			AndroidPermissions.requestPermissions(['READ_EXTERNAL_STORAGE', 'WRITE_EXTERNAL_STORAGE']);

		if (!AndroidEnvironment.isExternalStorageManager())
		{
			if (AndroidVersion.SDK_INT >= AndroidVersionCode.S)
				AndroidSettings.requestSetting('REQUEST_MANAGE_MEDIA');
			AndroidSettings.requestSetting('MANAGE_APP_ALL_FILES_ACCESS_PERMISSION');
		}

		if ((AndroidVersion.SDK_INT >= AndroidVersionCode.TIRAMISU
			&& !AndroidPermissions.getGrantedPermissions().contains('android.permission.READ_MEDIA_IMAGES'))
			|| (AndroidVersion.SDK_INT < AndroidVersionCode.TIRAMISU
				&& !AndroidPermissions.getGrantedPermissions().contains('android.permission.READ_EXTERNAL_STORAGE')))
			CoolUtil.showPopUp('If you accepted the permissions you are all good!' + '\nIf you didn\'t then expect a crash' + '\nPress OK to see what happens',
				'Notice!');

		try
		{
			var dir:String = StorageUtil.getStorageDirectory();
			if (!FileSystem.exists(dir))
				FileSystem.createDirectory(dir);
		}
		catch (e:Dynamic)
		{
			// jangan keluar diam-diam; cukup beri tahu
			CoolUtil.showPopUp('Please create directory to\n' + StorageUtil.getStorageDirectory(true) + '\nthen restart the game', 'Error!');
		}
	}

	public static function checkExternalPaths(?splitStorage = false):Array<String>
	{
		var process = new Process('grep -o "/storage/....-...." /proc/mounts | paste -sd \',\'');
		var paths:String = process.stdout.readAll().toString();
		if (splitStorage)
			paths = paths.replace('/storage/', '');
		return paths.split(',');
	}

	public static function getExternalDirectory(externalDir:String):String
	{
		var daPath:String = '';
		for (path in checkExternalPaths())
			if (path.contains(externalDir))
				daPath = path;

		daPath = Path.addTrailingSlash(daPath.endsWith("\n") ? daPath.substr(0, daPath.length - 1) : daPath);
		return daPath;
	}
	#end
	#end
}

#if android
@:runtimeValue
enum abstract StorageType(String) from String to String
{
	var EXTERNAL_DATA = "EXTERNAL_DATA";
	var EXTERNAL_OBB = "EXTERNAL_OBB";
	var EXTERNAL_MEDIA = "EXTERNAL_MEDIA";
	var EXTERNAL = "EXTERNAL";

	public static function fromStr(str:String):String
	{
		final dataDir:String = Std.string(AndroidContext.getExternalFilesDir());
		final obbDir:String = Std.string(AndroidContext.getObbDir());
		final root:String = Std.string(AndroidEnvironment.getExternalStorageDirectory());
		final mediaDir:String = root + '/Android/media/' + Std.string(lime.app.Application.current.meta.get('packageName'));
		final externalDir:String = root + '/' + StorageUtil.fileLocal;

		return switch (str)
		{
			case "EXTERNAL_DATA": dataDir;
			case "EXTERNAL_OBB": obbDir;
			case "EXTERNAL_MEDIA": mediaDir;
			case "EXTERNAL": externalDir;
			default: StorageUtil.getExternalDirectory(str) + '.' + StorageUtil.fileLocal;
		}
	}

	public static function fromStrForce(str:String):String
	{
		final root:String = StorageUtil.forcedPath;
		final pkg:String = StorageUtil.packageNameLocal;

		return switch (str)
		{
			case "EXTERNAL_DATA": root + 'Android/data/' + pkg + '/files';
			case "EXTERNAL_OBB": root + 'Android/obb/' + pkg;
			case "EXTERNAL_MEDIA": root + 'Android/media/' + pkg;
			case "EXTERNAL": root + StorageUtil.fileLocal;
			default: StorageUtil.getExternalDirectory(str) + '.' + StorageUtil.fileLocal;
		}
	}
}
#end
