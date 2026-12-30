# Warning

警告：源openaugustus.zip没有navites，已更新

# Language

[English](https://github.com/yu114514comkk/OpenAugustus/blob/main/README.md)
[中文(Chinese)](https://github.com/yu114514comkk/OpenAugustus/blob/main/README_ZH.MD)

# Run

下载 Releases

查看 readmebeforerun.txt 并运行 runaugustus.bat 启动 OpenAugustus

# OpenAugustus

**Augustus b4.23.3** 的完整、可编译、语义清理后的纯 Java（JDK 8）源码重建（Minecraft 1.8.8/1.8.9 + OptiFine HD U M5 + ShadersMod + Baritone 1.2.19 + WDL 1.8.9 + JLayer 1.0.1 + TheAltening + ViaVersion 5.7.1 / ViaBackwards / ViaRewind / ViaAprilFools / ViaLegacy + ElectricLauncher）。

所有运行时字节码、JNIC 原生方法（`client_jnic.dll` 和 `launcher_jnic.dll`）、内嵌资源、运行时依赖、服务器下发的加密密钥、认证后客户端初始化，以及混淆/反编译的源码产物，均已还原为干净可读的 Java（`4,884` 个源文件，`0` 个混淆包、类、字段、方法、`$` 内部类文件，或 `varN`/`labelN` 局部变量）。原始离线 vendor/launcher/backend 入口点（`ElectricLauncherMain`、`LauncherBootstrap`、`EncryptedClassLoader`、`AugustusServerClient`、`AugustusServerHandler`、`net.augustus.vendor.*` 下的 `OnlineConfigManager`）以可编译形式保留供参考，同时从 `Start`/`Main` 静态不可达。

## 备份镜像（反 DMCA）

> [!IMPORTANT]
> **保存/收藏反 DMCA 备份镜像：** https://deobf.su/yxzero/openaugustus
>
> 请收藏此镜像——如果本 GitHub 仓库被下架，完整源码和未来更新仍可在 https://deobf.su/yxzero/openaugustus 获取。

## Discord

加入 Discord 获取未来更新、讨论以及更多去混淆客户端：https://discord.adjust.wtf

## 快速开始（预构建 Release）

你不需要从源码构建才能运行 OpenAugustus——从 **Releases** 页面获取预构建的 Prism Launcher 包（`OpenAugustus-b4.23.3-Prism.zip`）：

1. 从 **Releases** 下载预构建的 `.zip`。
2. 打开 **Prism Launcher** → 点击 **Add Instance** → **Import** → 选择 `.zip`（或将其拖入 Prism）。
3. 确保为该实例选择 **Java 8**（Prism 会自动选择/提供 Java 8）并点击 **Launch**——Prism 会在 Windows、macOS 和 Linux 上自动获取原版 1.8 资源和对应系统的 LWJGL 原生库。

---

## 项目结构

```text
openaugustus/
├── pom.xml                                        # Maven 项目（JDK 8）
├── libs/
│   └── augustus-runtime-deps.jar                  # 打包的第三方运行时库
└── src/main/
    ├── java/                                      # 4,884 个干净的 Java 源文件（零混淆目录或 $ 文件）
    │   ├── Start.java                             # 本地客户端启动入口
    │   ├── net/minecraft/                         # Minecraft 1.8.8/1.8.9（1,583 个文件，MCP 映射，内部类已重新嵌套）
    │   ├── net/augustus/                          # Augustus b4.23.3 客户端与模块（1,962 个文件）
    │   │   ├── modules/                           # Combat、Movement、World、Render、Player、Legit、Latency、Misc、Fun 及各模式
    │   │   ├── settings/                          # 设置类型、选项、属性及序列化
    │   │   ├── events/                            # EventManager、68 个 DietrichEvents2 事件及监听器接口
    │   │   ├── commands/                          # 命令分发器及 30 个客户端命令
    │   │   ├── clickgui/, ui/, font/, render/     # ClickGUI、菜单、Unicode 字体、着色器及 HUD 渲染
    │   │   ├── cosmetics/                         # MoreCosmetics、GeckoLib 模型及 Molang 解析器/AST
    │   │   ├── config/, quests/, ai/, viaversion/, utils/  # 配置、任务、ONNX 旋转、ViaVersion 及辅助工具
    │   │   └── vendor/                            # 还原的 ElectricLauncher、认证包、加密及服务器栈（341 个文件）
    │   ├── net/optifine/                          # OptiFine HD U M5 + ShadersMod（358 个文件）
    │   ├── baritone/                              # Baritone 1.2.19（324 个文件）
    │   ├── wdl/                                   # World Downloader 1.8.9（103 个文件）
    │   ├── javazoom/                              # JLayer 1.0.1 MP3 解码器/播放器（71 个文件）
    │   ├── com/thealtening/, org/json/            # TheAltening 认证与 json-simple（26 个文件）
    │   ├── net/raphimc/                           # ViaLegacy（362 个文件）
    │   └── net/labymod/, net/lenni0451/, net/arikia/, ...
    └── resources/                                 # 资源（字体、着色器、音效、披风、装饰、资源包、ViaVersion 数据、ONNX 原生库）
```

---

## 构建

需要 **JDK 8**（含 JavaFX `jfxrt.jar` 供 `ElectricLauncher` 使用）和 **Maven 3.x**：

```bash
mvn compile
```

项目可干净编译到 `target/classes`（`6,229` 个编译类，零 `native` JNIC 依赖）。

### 离线与服务器后端功能

所有本地游戏玩法、ClickGUI、本地及加密 `.json` 配置、自定义披风、自身装饰、着色器、Baritone、WDL，以及多版本协议转换（通过 ViaVersion/ViaLegacy 支持 `1.7.2`–`1.21.11`）均完全离线运行。

仅依赖 `connect.electriclauncher.de:1338` 的功能被有意断开：
- 云端配置浏览/上传（`OnlineConfigManager`）
- Augustus IRC / AquaMessenger（`AquaMessengerClient`）
- 其他玩家的 Augustus 标签/装饰同步
- 服务器下发的每日任务（`QuestManager`）及 Augustus 账号等级/EP/等级（`ClientUserProfile`）

---

## 保护层分析与各层破解方式

Augustus b4.23.3 使用多层保护栈，结合加密内存类加载器、Zelix KlassMaster（ZKM）、JNIC 原生编译、自定义 mTLS/RSA/AES-256-GCM 后端协议、静默反破解破坏，以及字节码反编译后残留的混淆标识符/ZKM 脚手架。以下是每种机制及其破解方式。

### 1. 加密内存客户端归档（`ElectricLauncher` / `EncryptedClassLoader`）

- **保护：** 客户端 JAR 从不以明文写入磁盘。`ElectricLauncher` 通过 TLS 认证，在内存中获取并解密归档（`ClientArchiveHolder`、自定义 `AesCrypto` 和 `ByteRotator`），并通过 `EncryptedClassLoader` 使用十六进制命名的加密条目加载类，同时附带打包的流式 ZIP 依赖（`csize = 0` 数据描述符）。
- **破解：** 在主菜单和游戏内捕获实时 HotSpot 8 进程内存转储。直接从进程内存提取完整的已解密客户端字节码（`6,122` 个类）和第三方库，包括对 `csize = 0` ZIP 本地文件头进行流式解压，以恢复标准中央目录提取器遗漏的 16 个类（尤其是 ViaVersion 所需的 `UserConnectionViaAPI`、`StructuredDataTypeBase` 和 `FlowSequenceEndToken`）。

### 2. Zelix KlassMaster（ZKM）字节码混淆

- **保护：** 客户端和启动器 JAR 均被 ZKM 重度混淆：
  - 全局及每类 `invokedynamic` 调用点混淆（`net/4p`、`net/4r`、`net/4x` 以及 `launcher/4e`、`launcher/4j`、`launcher/4s`）
  - 在 `<clinit>` 中初始化的 DES 加密字符串和数字常量表
  - 过程间 64 位调用点密钥传播（`long` 及拆分的 `short`/`int`/`char` 参数与每类常量异或）
  - 控制流平坦化（状态机分发循环）、静态不透明谓词及合成异常处理器
  - 跨类、字段和方法的标识符重命名
- **破解：** 构建自定义基于 ASM 的去混淆流水线，静态解析每一层：
  1. 在调用图上传播过程间 ZKM 调用点密钥。
  2. 解密所有 DES 字符串、整数和长整型常量表，并在调用点内联。
  3. 将全局和每类本地 `invokedynamic` 站点解析回直接的 `INVOKE*` / `GET*` / `PUT*` 指令。
  4. 展开控制流状态机，折叠静态不透明谓词，剥离死异常处理器。
  5. 在反编译前重映射 Minecraft 1.8.8/1.8.9、OptiFine、Baritone 以及已命名的 Augustus 模块/设置，然后使用 Vineflower/Fernflower 反编译。

### 3. JNIC 原生编译（`client_jnic.dll` 与 `launcher_jnic.dll`）

- **保护：** `50` 个敏感方法（客户端 `27` 个——包括旋转/移动模式、核心模块辅助方法及 `AugustusServerHandler`——加上 `ElectricLauncher` 中 `23` 个）通过 JNIC 编译为 x64 原生代码，打包进两个 DLL（客户端约 18 MB，启动器约 11.5 MB），运行时由 `dev.jnic.*.JNICLoader` 解包。其中若干类为 *混合* ZKM+JNIC 类，其原生 `<clinit>` 在原生代码中初始化 ZKM DES/移位/本地 Indy 表。
- **破解：**
  1. 直接从转储/资源中提取两个未包装的 JNIC DLL（两个 DLL 均未使用原生虚拟化或反转储保护）。
  2. 构建带有自定义 JNI 结构体/虚表头（`jni_ida.h`）注释的 IDA Pro 数据库，并解析所有全局 `jclass`、`jmethodID` 和 `jfieldID` 句柄表。
  3. 使用 **Unicorn x64 CPU 模拟** 运行原生 `<clinit>` 例程，提取精确的混合 ZKM DES 密钥、移位表和本地 Indy 分发映射。
  4. 将所有 `50` 个原生方法提升回经过验证的 1:1 纯 Java 实现，并彻底移除 JNIC 加载器桩和 `.dat` DLL 二进制块。

### 4. 自定义 mTLS / RSA / AES-256-GCM 传输与服务器下发配置密钥

- **保护：** `AugustusServerClient` 与 `connect.electriclauncher.de:1338` 建立双向 TLS 连接（`client.p12` + `truststore.jks`），解码矩阵混淆的 RSA 密钥（`VendorRsaKeyStore` / `RsaKeyMatrixCodec`），并派生 AES-256-GCM 会话密钥。关键在于，用于加密/解密用户 `.json` 配置和剪贴板导出的 **32 字节 AES-256 密钥** 并未存储在字节码中：`ModuleConfigStorage.aesKey` 在 `<clinit>` 中初始化为哑密钥，服务器仅在认证后通过 `ConfigEncryptionKeyPacket` 下发真实密钥（写入 `ModuleConfigStorage.aesKey` 和 `ClipboardConfigCodec.aesKey`）。
- **破解：** 由于 `ConfigEncryptionKeyPacket` 在菜单转储时尚未填充密钥，对菜单转储和游戏内转储之间所有 `5,506` 个已加载 `net/*` 类的每个静态 `byte[]` 镜像进行差异比对，精确定位到确切的 `byte[32]` 堆对象（`ModuleConfigStorage.aesKey` / `ClipboardConfigCodec.aesKey`）。嵌入恢复的密钥后，恢复了加密 Augustus 配置的完整解密与保存。

### 5. 静默反破解破坏与认证门控初始化

- **保护：** 未认证时 Augustus 不会立即崩溃，而是内置微妙破坏替代实现，并将核心本地子系统门控在认证后包处理器（`AugustusServerHandler` 中的 `AuthSuccessPacket`）内：
  - **被破坏的旋转辅助（`YawPitchHelper` → `PlayerRotationHandler`）：** 认证前，`Augustus.yawPitchHelper` 使用 `YawPitchHelper`，其将 yaw 包裹到 `[-360, 360)` 而非 `[-180, 180)`，反转 `S08PacketPlayerPosLook` 上的同步条件，忽略 yaw `>= 500`，并省略旋转回调。
  - **被破坏的鼠标滚轮追踪器（`ScaledMouseWheelTracker` → `MouseWheelTracker`）：** 认证前，`Augustus.mouseWheelTracker` 将 `Mouse.getDWheel() * 4` 相乘并覆盖而非累加。
  - **认证门控子系统：** ViaVersion / ViaBackwards / ViaRewind / ViaAprilFools / ViaLegacy（`ViaAugustus.initialize`）、Alt Manager 皮肤预加载（`MinotarAvatarCache.preloadAccountAvatars`）以及 `alarm.ogg` 提取仅在 `AuthSuccessPacket` 后运行。
  - **Killswitch 与时间戳陷阱：** `AntiSamplerGuard` 可将真实 RNG（`DefaultRandomGenerator`）替换为常量值破坏 RNG（`DeterministicRandomProvider`）；`LicenseTimestampStore.timestampBytes` 检查启动器注入 `assets/augustus/pictures/logo_64x64.png` 的 6 天启动时间戳，横跨 45 个模块；`VendorSessionTicker` 将 tick 执行与后端心跳绑定。
- **破解：** 将两个内存转储中实时 `Augustus` 单例字段与反编译启动路径比对，并审计 `AugustusServerHandler` 的每个分支：
  - 在 `Augustus.initializeClient` 中直接初始化 `PlayerRotationHandler`、`MouseWheelTracker`、`MinotarAvatarCache.preloadAccountAvatars`、`alarm.ogg` 提取以及异步 `ViaAugustus.initialize`（同时修复 `ViaLegacyGameProfileFetcher` 中的静态初始化顺序 bug）。
  - 在启动器注入的 `logo_64x64.png` 时间戳资源缺失时，于 `ProtectorManager.readTimestampHeader` 中添加独立时间戳回退。
  - 将非 vendor 游戏 tick 逻辑从 `VendorSessionTicker` 解耦到 `Minecraft.java`，并通过完整静态字节码可达性分析验证所有离线 vendor/launcher/backend 入口点（`ElectricLauncherMain`、`LauncherBootstrap`、`EncryptedClassLoader`、`AugustusServerClient`、`AugustusServerHandler`、`OnlineConfigManager`）从 `Start`/`Main` 保持 **0** 条可达路径。

### 6. 源码清理与语义重映射

- **产物：** 字节码去混淆和反编译后，源码仍包含死 ZKM 密钥参数（`long`/`short`/`int`/`char` 调用点密钥）、未使用的 `HashMap(13)` 缓存、`a(byte[])` 解码器、流保护桩、混淆包/标识符（`net.augustus.obf`、`baritone.obf`、`C_*`/`B_*`/`L_*`/`f_4*`/`m_4*`）、`varN`/`labelN` 反编译局部变量，以及 `914` 个平坦化的 `$` 内部类文件。
- **破解：**
  1. 运行全程序 ASM 活性分析 + `javac` AST 遍历，剥离所有已证明死的 ZKM 参数、密钥表达式、缓存、解码器和 `ZkmNameMapper`。
  2. 通过 `javac` AST 重构，将所有 `2,064` 个混淆类、`18,915` 个字段和 `16,727` 个方法覆写组重命名并迁移到干净的语义/上游包和名称。
  3. 替换反编译局部变量/标签/强制转换/桥接方法，并将所有 `914` 个 `$` 内部类重新嵌套回其外围文件。
  4. 通过 ASM 字节码等价性检查和差分运行时测试，对照基线类验证精确行为。

---

## 致谢

整个客户端去混淆任务由 **Gemini 4 Neon Extra High** 完成。
