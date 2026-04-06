# BatchResize Studio - Keyboard Shortcuts & Features

## 🎨 New UI Features

- **Modern Dark Theme** with teal accent colors
- **Live Preview Updates** - Preview automatically refreshes when you change settings
- **Sortable Columns** - Click column headers to sort by filename, width, height, or custom settings
- **Aspect Ratio Lock** - Automatically maintains proportions when resizing
- **Progress Tracking** - Real-time ETA and processing speed during batch operations
- **Drag & Drop** - Drag files or folders directly into the app
- **Folder Watching** - Automatically detect new/modified/deleted images in watched folders
- **Context Menu** - Right-click for quick actions

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+O` | Add files |
| `Ctrl+Shift+O` | Add folder |
| `Ctrl+W` | Clear all files |
| `Ctrl+R` | Preview selected image |
| `F5` | Refresh preview |
| `Ctrl+A` | Select all files |
| `Delete` | Remove selected files |
| `Double-click` | Preview image in list |
| `Right-click` | Show context menu |
| `Enter` | Start batch processing |
| `Escape` | Clear selection |

## 🖱️ Mouse Actions

- **Drag & Drop**: Drag image files or folders directly into the window
- **Double-click**: Quick preview of any image in the queue
- **Right-click**: Context menu with options:
  - Preview
  - Remove
  - Select All
  - Invert Selection
  - Open in Explorer
- **Click Column Headers**: Sort by filename, width, height, or custom status

## 💡 Tips & Tricks

1. **Quick Preview**: Double-click any file in the queue to instantly preview it
2. **Batch Selection**: Use `Ctrl+A` to select all files, then `Delete` to clear
3. **Sort Smart**: Click column headers to organize your files by size or name
4. **Live Updates**: Change filter or sharpen settings and watch the preview update automatically
5. **Aspect Lock**: Enable aspect ratio lock to maintain proportions when entering dimensions
6. **ETA Display**: During batch processing, see estimated time remaining
7. **Custom Per-Image**: Select a file and enable override to set unique dimensions for specific images
8. **Drag & Drop**: Simply drag files or folders from Explorer into the app
9. **Folder Watch**: Enable folder watching to automatically add new images as they're created
10. **Context Menu**: Right-click on files for quick actions

## 🚀 Quick Start

1. **Drag & drop** images or folders, or press `Ctrl+O` to select files
2. Set your desired dimensions in the Global Size section
3. Choose resampling filter (Lanczos recommended for best quality)
4. Select output location and naming options
5. Press `Enter` or click "▶ START BATCH" to process

## 🎯 Advanced Features

- **Multiple Resize Modes**: Pixels, Percent, Fit Longest, Fit Shortest
- **Format Conversion**: Convert between JPEG, PNG, WEBP, BMP, TIFF
- **Quality Control**: Adjust JPEG quality from 1-100
- **Sharpen Filter**: Optional post-resize sharpening with adjustable intensity
- **Custom Naming**: Use templates with `{name}`, `{w}`, `{h}`, `{n}` placeholders
- **Per-Image Override**: Set unique dimensions for individual files
- **Folder Monitoring**: Watch folders for changes and auto-add new images
- **Batch Selection**: Select all, invert selection, or use context menu
- **Smart Sorting**: Sort by name, dimensions, file size, type, or date

## 👁️ Folder Watching

When you add a folder with "Watch folder for changes" enabled:
- New images added to the folder are automatically detected
- Modified images are updated in the queue
- Deleted images are removed from the queue
- Works recursively with subdirectories
- Visual indicator shows which folders are being watched

---

**Version**: 1.0  
**Built with**: Python + Tkinter + Pillow + tkinterdnd2 + watchdog
