# entgeist

entgeist 基于 Om Lahore 的 [RemoveMacAI](https://github.com/omlahore/RemoveMacAI)，后者基于 4evy 的 [pared](https://github.com/4evy/pared)。entgeist 是独立的项目，没有许可证密钥，也不出售任何内容。

[English](README.md) | 简体中文

关闭 Mac 上的 Apple Intelligence，并删除它下载的模型。每项更改在执行前都会先列给你看。设置可以恢复。清理储存空间时，快照和不可用的模拟器会立即删除，不会移到废纸篓。应用免费、开源，界面支持简体中文。

<p align="center">
  <a href="https://github.com/bj-data-eng/entgeist/releases/latest/download/entgeist.zip"><img src="docs/download.svg" alt="下载 Mac 版" width="236" height="56"></a>
</p>

## 安装

### 应用

从[最新版本](https://github.com/bj-data-eng/entgeist/releases/latest)下载 `entgeist.zip`，解压后把 entgeist 拖到“应用程序”。应用只有临时签名，没有经过 Apple 公证，所以 macOS 会阻止用浏览器下载的副本。请在“系统设置” › “隐私与安全性”中点击“仍要打开”。

也可以在“终端”里运行下面这行，它会下载最新版本、核对 SHA-256 校验和并打开应用。如果你的网络连不上 raw.githubusercontent.com，请改用上面的 zip。

```sh
curl -fsSL https://raw.githubusercontent.com/bj-data-eng/entgeist/main/install.sh | bash -s app
```

### 命令行

```sh
curl -fsSL https://raw.githubusercontent.com/bj-data-eng/entgeist/main/install.sh | bash
```

## 使用

打开应用，点击“关闭 Apple Intelligence…”，查看更改列表，然后点击“应用”。macOS 会要求你在“系统设置” › “通用” › “设备管理”中安装一个描述文件，这一步只能由你自己点击。

想保留某项功能（例如写作工具或 Siri），在 Apple Intelligence 页面把它打开即可。保留的功能会保留它需要的模型，因此腾出的空间会少一些。

侧边栏的“显示更多工具”里还有：关闭分析数据和个性化广告、减少弹窗、调整访达和程序坞、关闭其他应用的后台项目、清理磁盘空间。

常用命令：

| 命令 | 作用 |
|---|---|
| `entgeist` | 显示 Apple Intelligence 的状态，然后将其关闭 |
| `entgeist status` | 显示每项功能的状态和模型大小 |
| `entgeist off --keep writing-tools` | 关闭 Apple Intelligence，但保留写作工具 |
| `entgeist on` | 重新打开 Apple Intelligence |
| `entgeist revert` | 撤销 entgeist 所做的全部更改 |

## 常见问题

**macOS 更新后会恢复原样吗？**
描述文件在更新后仍然有效。如果更新重置了其他设置，entgeist 会显示哪些设置没有应用，你可以重新应用。

**删除模型后，“储存空间”里仍然显示 Apple Intelligence。**
macOS 会按自己的安排删除这些文件，所以“储存空间”可能在一段时间内仍把它们计算在内。

**听写还能用吗？**
可以。听写是单独的设置，它的语音模型不会被删除。

**entgeist 会联网吗？**
它不收集使用统计。点击“检查更新…”时，它会向 GitHub 查询最新版本号。开启每周检查后，它也会每周向 GitHub 查询版本号。

## 维护

在应用的“维护”页面，可以打开两项自动任务：macOS 更新后登录时恢复被重置的设置，以及每个星期日把可以自行重建的文件移到废纸篓。也可以使用命令行：

```sh
entgeist maintenance watch on
entgeist maintenance clean on
```

个人知识图谱停止后，entgeist 会在每次登录时检查，并在需要时再次停止它。

## 系统要求

搭载 Apple 芯片的 Mac，运行 macOS 15.1 或更高版本。

## 卸载

在应用中点击“全部撤销”，或运行 `entgeist revert`，然后删除应用。

更多内容（完整功能列表、MDM 部署、iPhone 和 iPad 描述文件、工作原理）请看[英文说明](README.md)。遇到问题可以在 [Issues](https://github.com/bj-data-eng/entgeist/issues) 里用中文反馈。
