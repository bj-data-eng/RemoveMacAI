# RemoveMacAI

这是 [Om Lahore 的 RemoveMacAI](https://github.com/omlahore/RemoveMacAI) 的修改版。所有功能都不需要许可证密钥。两个项目分别发布。

[English](README.md) | 简体中文

关闭 Mac 上的 Apple Intelligence，并删除它下载的模型。每项更改在执行前都会先列给你看。设置可以恢复。清理储存空间时，快照和不可用的模拟器会立即删除，不会移到废纸篓。应用免费、开源，界面支持简体中文。

<p align="center">
  <a href="https://github.com/bj-data-eng/RemoveMacAI/releases/latest/download/RemoveMacAI.zip"><img src="docs/download.svg" alt="下载 Mac 版" width="236" height="56"></a>
</p>

## 安装

### 应用

从[最新版本](https://github.com/bj-data-eng/RemoveMacAI/releases/latest)下载 `RemoveMacAI.zip`，解压后把 RemoveMacAI 拖到“应用程序”。应用只有临时签名，没有经过 Apple 公证，所以 macOS 会阻止用浏览器下载的副本。请在“系统设置” › “隐私与安全性”中点击“仍要打开”。

也可以在“终端”里运行下面这行，它会下载最新版本、核对 SHA-256 校验和并打开应用。如果你的网络连不上 raw.githubusercontent.com，请改用上面的 zip。

```sh
curl -fsSL https://raw.githubusercontent.com/bj-data-eng/RemoveMacAI/main/install.sh | bash -s app
```

### 命令行

```sh
curl -fsSL https://raw.githubusercontent.com/bj-data-eng/RemoveMacAI/main/install.sh | bash
```

## 使用

打开应用，点击“关闭 Apple Intelligence…”，查看更改列表，然后点击“应用”。macOS 会要求你在“系统设置” › “通用” › “设备管理”中安装一个描述文件，这一步只能由你自己点击。

想保留某项功能（例如写作工具或 Siri），在 Apple Intelligence 页面把它打开即可。保留的功能会保留它需要的模型，因此腾出的空间会少一些。

侧边栏的“显示更多工具”里还有：关闭分析数据和个性化广告、减少弹窗、调整访达和程序坞、关闭其他应用的后台项目、清理磁盘空间。

常用命令：

| 命令 | 作用 |
|---|---|
| `removemacai` | 显示 Apple Intelligence 的状态，然后将其关闭 |
| `removemacai status` | 显示每项功能的状态和模型大小 |
| `removemacai off --keep writing-tools` | 关闭 Apple Intelligence，但保留写作工具 |
| `removemacai on` | 重新打开 Apple Intelligence |
| `removemacai revert` | 撤销 RemoveMacAI 所做的全部更改 |

## 常见问题

**macOS 更新后会恢复原样吗？**
描述文件在更新后仍然有效。如果更新重置了其他设置，RemoveMacAI 会显示哪些设置没有应用，你可以重新应用。

**macOS 更新下载到一半停住了。**
RemoveMacAI 1.3.3 及更早版本安装的描述文件会导致这个问题：macOS 会反复重试被阻止的模型，在 Mac 保持唤醒的情况下大约持续 2 小时，之后才会安装更新（[#109](https://github.com/omlahore/RemoveMacAI/issues/109)）。请先更新到最新版本，并在更新 macOS 前至少 3 小时安装新的描述文件。已经开始的下载会继续重试旧地址，直到超时，重新启动也不会中断它。

**删除模型后，“储存空间”里仍然显示 Apple Intelligence。**
macOS 会按自己的安排删除这些文件，所以“储存空间”可能在一段时间内仍把它们计算在内。

**听写还能用吗？**
可以。听写是单独的设置，它的语音模型不会被删除。

**RemoveMacAI 会联网吗？**
它不收集使用统计。点击“检查更新…”时，它会向 GitHub 查询最新版本号。开启每周检查后，它也会每周向 GitHub 查询版本号。

## 维护

在应用的“维护”页面，可以打开两项自动任务：macOS 更新后登录时恢复被重置的设置，以及每个星期日把可以自行重建的文件移到废纸篓。也可以使用命令行：

```sh
removemacai maintenance watch on
removemacai maintenance clean on
```

个人知识图谱停止后，RemoveMacAI 会在每次登录时检查，并在需要时再次停止它。

## 系统要求

搭载 Apple 芯片的 Mac，运行 macOS 15.1 或更高版本。

## 卸载

在应用中点击“全部撤销”，或运行 `removemacai revert`，然后删除应用。

更多内容（完整功能列表、MDM 部署、iPhone 和 iPad 描述文件、工作原理）请看[英文说明](README.md)。遇到问题可以在 [Issues](https://github.com/bj-data-eng/RemoveMacAI/issues) 里用中文反馈。
