# dood

dood 是一个面向 Ubuntu 桌面的轻量待办小组件。它默认贴在屏幕左侧，以半透明深色面板展示日历、近期截止任务和长期任务，适合常驻桌面快速查看。

## 功能

- 主界面常驻日历。
- 点击日期后，可直接给选中的日期添加截止任务。
- 显示选中日期截止的任务。
- 显示最近 7 天内截止的任务，并按截止日期排序。
- 显示没有截止日期的长期任务。
- 任务勾选完成后，会继续保留在对应日历日期中。
- 最近 7 天任务栏中，已完成任务会在完成 24 小时后自动隐藏。
- 支持隐藏到托盘、从托盘显示、退出。
- 默认以无边框桌面小组件模式启动。
- 支持用户级开机自启动。

## 运行环境

推荐环境：Ubuntu 22.04 或其他支持 GTK 3 和 PyGObject 的 Linux 桌面环境。

安装运行依赖：

```bash
sudo apt update
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-ayatanaappindicator3-0.1
```

托盘功能依赖 `gir1.2-ayatanaappindicator3-0.1`。如果没有安装，dood 仍可运行，但系统托盘功能不可用。

## 启动

在项目目录中运行：

```bash
python3 main.py
```

当前机器已配置本地启动命令：

```bash
dood
```

对应脚本路径：

```text
/home/librgod/.local/bin/dood
```

## 应用入口

应用菜单入口：

```text
/home/librgod/.local/share/applications/com.dood.todo.desktop
```

开机自启动入口：

```text
/home/librgod/.config/autostart/com.dood.todo.desktop
```

应用图标：

```text
assets/calendar-smile.svg
```

如果 GNOME 没有立即刷新应用名称或图标，可以执行：

```bash
update-desktop-database ~/.local/share/applications
xdg-desktop-menu forceupdate
```

在 Wayland 会话下，GNOME Shell 有时仍会缓存应用信息，可能需要注销后重新登录。

## 数据

任务数据保存在本地 JSON 文件中：

```text
data/tasks.json
```

该文件已被 `.gitignore` 忽略，个人任务数据不会被提交到 Git。

## 项目结构

```text
app.py          GTK 应用初始化、CSS/图标加载、托盘绑定
main.py         程序入口
main_window.py  主界面和小组件窗口行为
task_store.py   JSON 任务存储
task_row.py     单条任务组件
tray.py         Ayatana AppIndicator 托盘集成
style.css       GTK CSS 样式
assets/         图标和视觉资源
```

## 开发检查

Python 编译检查：

```bash
python3 -m py_compile app.py main.py main_window.py task_row.py task_store.py tray.py
```

校验桌面入口：

```bash
desktop-file-validate ~/.local/share/applications/com.dood.todo.desktop
desktop-file-validate ~/.config/autostart/com.dood.todo.desktop
```

## 说明

dood 默认设置 `GDK_BACKEND=x11`。原因是 GNOME Wayland 对窗口绝对定位限制较多，而小组件需要稳定贴在屏幕左侧并支持手动拖动。
