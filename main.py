import os
import sys
import tkinter as tk
from tkinter import messagebox, filedialog, ttk, colorchooser
from PIL import Image, ImageTk, ImageDraw, ImageFont
import json
from datetime import datetime

class ConfigManager:
    def __init__(self, config_file="config.json"):
        self.config_file = config_file
        self.default_config = {
            "default_font_size": 32,
            "default_text_color": "#000000",
            "default_text_opacity": 128,
            "default_position": "center",
            "default_rotation": 0,
            "default_image_opacity": 128,
            "default_image_scale": 1.0,
            "recent_files": []
        }
        self.load_config()
    
    def load_config(self):
        """加载配置文件"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            else:
                self.config = self.default_config.copy()
        except Exception as e:
            print(f"加载配置失败: {e}")
            self.config = self.default_config.copy()
    
    def save_config(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"保存配置失败: {e}")
    
    def get(self, key, default=None):
        """获取配置值"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """设置配置值"""
        self.config[key] = value
        self.save_config()
    
    def add_recent_file(self, file_path):
        """添加最近使用的文件"""
        recent_files = self.get("recent_files", [])
        if file_path in recent_files:
            recent_files.remove(file_path)
        recent_files.insert(0, file_path)
        if len(recent_files) > 10:
            recent_files = recent_files[:10]
        self.set("recent_files", recent_files)

class TemplateManager:
    def __init__(self, template_dir="templates"):
        self.template_dir = template_dir
        if not os.path.exists(template_dir):
            os.makedirs(template_dir)
    
    def save_template(self, template_name, template_data):
        """保存水印模板"""
        try:
            file_path = os.path.join(self.template_dir, f"{template_name}.json")
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(template_data, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"保存模板失败: {e}")
            return False
    
    def load_template(self, template_name):
        """加载水印模板"""
        try:
            file_path = os.path.join(self.template_dir, f"{template_name}.json")
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return None
        except Exception as e:
            print(f"加载模板失败: {e}")
            return None
    
    def get_template_list(self):
        """获取所有模板列表"""
        templates = []
        if os.path.exists(self.template_dir):
            for file in os.listdir(self.template_dir):
                if file.endswith('.json'):
                    templates.append(file[:-5])
        return sorted(templates)
    
    def delete_template(self, template_name):
        """删除模板"""
        try:
            file_path = os.path.join(self.template_dir, f"{template_name}.json")
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception as e:
            print(f"删除模板失败: {e}")
            return False

class WatermarkApp:
    def __init__(self, root):
        self.root = root
        self.root.title("高级水印工具")
        self.root.geometry("1050x700")
        self.root.minsize(850, 650)
        
        # 设置主题
        self.style = ttk.Style()
        # 尝试使用系统主题
        available_themes = self.style.theme_names()
        if 'clam' in available_themes:
            self.style.theme_use('clam')
        elif 'alt' in available_themes:
            self.style.theme_use('alt')
        
        # 自定义样式
        self.setup_styles()
        
        # 初始化管理器
        self.config_manager = ConfigManager()
        self.template_manager = TemplateManager()
        
        # 初始化变量
        self.original_image = None
        self.current_image = None
        self.image_tk = None
        self.watermark_type = tk.StringVar(value="text")
        self.watermark_text = tk.StringVar(value="水印文本")
        self.font_size = tk.IntVar(value=self.config_manager.get("default_font_size", 32))
        self.text_color = tk.StringVar(value=self.config_manager.get("default_text_color", "#000000"))
        self.opacity = tk.IntVar(value=self.config_manager.get("default_text_opacity", 128))
        self.position = tk.StringVar(value=self.config_manager.get("default_position", "center"))
        self.rotation = tk.IntVar(value=self.config_manager.get("default_rotation", 0))
        self.watermark_image_path = tk.StringVar(value="")
        self.image_scale = tk.DoubleVar(value=self.config_manager.get("default_image_scale", 1.0))
        self.preview_scale = 1.0
        self.image_scale_str = tk.StringVar(value=f"{self.image_scale.get():.1f}")
        self.font_size_str = tk.StringVar(value=str(self.font_size.get()))
        self.opacity_str = tk.StringVar(value=str(self.opacity.get()))
        self.rotation_str = tk.StringVar(value=str(self.rotation.get()))
        self.status_text = tk.StringVar(value="就绪")
        
        # 创建界面
        self.create_ui()
        
        # 绑定事件
        self.bind_events()
    
    def setup_styles(self):
        """设置自定义样式"""
        # 主按钮样式
        self.style.configure('Primary.TButton',
                            background='#4a7abc',
                            foreground='white',
                            padding=(10, 5),
                            font=('微软雅黑', 9))
        self.style.map('Primary.TButton',
                      background=[('active', '#3a6ab9')])
        
        # 次要按钮样式
        self.style.configure('Secondary.TButton',
                            padding=(8, 3),
                            font=('微软雅黑', 9))
        
        # 标签样式
        self.style.configure('Heading.TLabel',
                            font=('微软雅黑', 11, 'bold'))
        
        # 框架样式
        self.style.configure('Card.TFrame',
                            background='#ffffff',
                            borderwidth=1,
                            relief='raised')
        
        # 标签框架样式
        self.style.configure('Custom.TLabelframe',
                            background='#f5f5f5',
                            labeloutside=False,
                            labelmargins=5)
        
        # 画布样式
        self.style.configure('Canvas.TFrame',
                            background='#e8e8e8')
    
    def create_ui(self):
        """创建用户界面"""
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="0")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建顶部菜单栏
        self.create_menu_bar()
        
        # 创建状态栏
        status_bar = ttk.Frame(main_frame, height=25, relief='sunken')
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        status_label = ttk.Label(status_bar, textvariable=self.status_text, anchor=tk.W, padding=(10, 3))
        status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # 主内容框架
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 左侧控制面板带滚动条
        control_frame = ttk.Frame(content_frame)
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5, ipady=5)
        
        # 创建Canvas作为滚动容器
        self.control_canvas = tk.Canvas(control_frame, bg="#ffffff", highlightthickness=0)
        self.control_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 添加滚动条
        control_scrollbar = ttk.Scrollbar(control_frame, orient=tk.VERTICAL, command=self.control_canvas.yview)
        control_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 配置Canvas与滚动条关联
        self.control_canvas.configure(yscrollcommand=control_scrollbar.set)
        
        # 创建内容框架
        self.control_content = ttk.Frame(self.control_canvas, style='Card.TFrame', padding="10")
        self.control_content_id = self.control_canvas.create_window((0, 0), window=self.control_content, anchor="nw")
        
        # 绑定Canvas大小变化事件
        self.control_content.bind("<Configure>", self._on_content_configure)
        self.control_canvas.bind("<Configure>", self._on_canvas_configure)
        
        # 绑定鼠标滚轮事件
        self.control_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.control_canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.control_canvas.bind_all("<Button-5>", self._on_mousewheel)
        
        # 右侧预览区域
        preview_frame = ttk.Frame(content_frame, style='Canvas.TFrame', padding="10")
        preview_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建预览画布
        self.canvas_frame = ttk.Frame(preview_frame, style='Canvas.TFrame', relief='sunken')
        self.canvas_frame.pack(fill=tk.BOTH, expand=True)
        self.canvas = tk.Canvas(self.canvas_frame, bg="#f0f0f0", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # 添加初始提示文字
        self.canvas.create_text(200, 150, text="请点击'选择图片'按钮导入图片", 
                              font=('微软雅黑', 12), fill="#999999")
        
        # 创建控制面板内容
        self.create_control_panel(control_frame)
    
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="打开图片", command=self.load_image, accelerator="Ctrl+O")
        file_menu.add_command(label="保存图片", command=self.save_image, accelerator="Ctrl+S")
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit, accelerator="Ctrl+Q")
        menubar.add_cascade(label="文件", menu=file_menu)
        
        # 编辑菜单
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="应用水印", command=self.apply_watermark, accelerator="Ctrl+W")
        edit_menu.add_separator()
        edit_menu.add_command(label="保存模板", command=self.save_template_dialog)
        edit_menu.add_command(label="应用模板", command=self.apply_template_dialog)
        menubar.add_cascade(label="编辑", menu=edit_menu)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="关于", command=self.show_about_dialog)
        menubar.add_cascade(label="帮助", menu=help_menu)
        
        self.root.config(menu=menubar)
    
    def _on_content_configure(self, event):
        """当内容框架大小变化时更新滚动区域"""
        # 更新Canvas的滚动区域
        self.control_canvas.configure(scrollregion=self.control_canvas.bbox("all"))
    
    def _on_canvas_configure(self, event):
        """当Canvas大小变化时调整内容框架宽度"""
        # 确保内容框架宽度与Canvas一致
        width = event.width
        self.control_canvas.itemconfig(self.control_content_id, width=width)
    
    def _on_mousewheel(self, event):
        """处理鼠标滚轮事件"""
        # 确保鼠标在Canvas上时才滚动
        if self.control_canvas.winfo_containing(event.x_root, event.y_root) == self.control_canvas:
            # 不同平台的鼠标滚轮事件处理
            if event.num == 4:  # Linux/BSD 向上滚动
                self.control_canvas.yview_scroll(-1, "units")
            elif event.num == 5:  # Linux/BSD 向下滚动
                self.control_canvas.yview_scroll(1, "units")
            elif event.delta:  # Windows/Mac滚轮事件
                self.control_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def create_control_panel(self, parent):
        """创建控制面板内容"""
        # 使用self.control_content作为容器，而不是直接使用parent
        
        # 文件操作按钮 - 只保留选择图片在顶部
        file_frame_top = ttk.LabelFrame(self.control_content, text="图片操作", style='Custom.TLabelframe', padding="8")
        file_frame_top.pack(fill=tk.X, pady=8)
        
        ttk.Button(file_frame_top, text="选择图片", command=self.load_image, style='Primary.TButton').pack(fill=tk.X, pady=5)
        
        # 水印类型选择
        type_frame = ttk.LabelFrame(self.control_content, text="水印类型", style='Custom.TLabelframe', padding="8")
        type_frame.pack(fill=tk.X, pady=8)
        
        type_container = ttk.Frame(type_frame)
        type_container.pack(fill=tk.X)
        ttk.Radiobutton(type_container, text="文本水印", variable=self.watermark_type, 
                       value="text", command=self.update_ui).pack(side=tk.LEFT, padx=10, pady=2)
        ttk.Radiobutton(type_container, text="图片水印", variable=self.watermark_type, 
                       value="image", command=self.update_ui).pack(side=tk.LEFT, padx=10, pady=2)
        
        # 创建一个容器来放置水印设置框架，保持它们在相同位置
        self.watermark_settings_container = ttk.Frame(self.control_content)
        self.watermark_settings_container.pack(fill=tk.X, pady=8)
        
        # 文本水印设置
        self.text_frame = ttk.LabelFrame(self.watermark_settings_container, text="文本设置", style='Custom.TLabelframe', padding="8")
        self.text_frame.pack(fill=tk.X)
        
        ttk.Label(self.text_frame, text="水印文本:", anchor=tk.W).pack(fill=tk.X, pady=(0, 2))
        ttk.Entry(self.text_frame, textvariable=self.watermark_text, font=('微软雅黑', 10)).pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(self.text_frame, text="字体大小:", anchor=tk.W).pack(fill=tk.X, pady=(0, 2))
        scale_frame = ttk.Frame(self.text_frame)
        scale_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Scale(scale_frame, from_=8, to=128, variable=self.font_size, 
                orient=tk.HORIZONTAL, length=150).pack(side=tk.LEFT, padx=5)
        ttk.Label(scale_frame, textvariable=self.font_size_str, width=3).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(self.text_frame, text="透明度:", anchor=tk.W).pack(fill=tk.X, pady=(0, 2))
        opacity_frame = ttk.Frame(self.text_frame)
        opacity_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Scale(opacity_frame, from_=0, to=255, variable=self.opacity, 
                 orient=tk.HORIZONTAL, length=150).pack(side=tk.LEFT, padx=5)
        ttk.Label(opacity_frame, textvariable=self.opacity_str, width=3).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(self.text_frame, text="文字颜色:", anchor=tk.W).pack(fill=tk.X, pady=(0, 2))
        color_frame = ttk.Frame(self.text_frame)
        color_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Entry(color_frame, textvariable=self.text_color, width=10).pack(side=tk.LEFT, padx=5)
        ttk.Button(color_frame, text="选择颜色", command=self.choose_color).pack(side=tk.LEFT, padx=5)
        
        # 图片水印设置
        self.image_frame = ttk.LabelFrame(self.watermark_settings_container, text="图片水印设置", style='Custom.TLabelframe', padding="8")
        self.image_frame.pack(fill=tk.X)
        self.image_frame.pack_forget()  # 初始隐藏
        
        # 水印图片选择 - 更醒目的样式
        ttk.Label(self.image_frame, text="水印图片:", anchor=tk.W, font=('微软雅黑', 10, 'bold')).pack(fill=tk.X, pady=(0, 2))
        ttk.Button(self.image_frame, text="选择水印图片", command=self.select_watermark_image, 
                  style='Primary.TButton', padding=(5, 3)).pack(fill=tk.X, pady=(0, 10))
        ttk.Label(self.image_frame, text="提示: 请先选择水印图片，再点击添加水印按钮", 
                 foreground="#666666", font=('微软雅黑', 9)).pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(self.image_frame, text="缩放比例:", anchor=tk.W).pack(fill=tk.X, pady=(0, 2))
        image_scale_frame = ttk.Frame(self.image_frame)
        image_scale_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Scale(image_scale_frame, from_=0.1, to=2.0, variable=self.image_scale, 
                 orient=tk.HORIZONTAL, length=150).pack(side=tk.LEFT, padx=5)
        ttk.Label(image_scale_frame, textvariable=self.image_scale_str, width=3).pack(side=tk.LEFT, padx=5)
        
        # 位置设置
        pos_frame = ttk.LabelFrame(self.control_content, text="位置设置", style='Custom.TLabelframe', padding="8")
        pos_frame.pack(fill=tk.X, pady=8)
        
        ttk.Label(pos_frame, text="位置:", anchor=tk.W).pack(fill=tk.X, pady=(0, 2))
        positions = ["top-left", "top-center", "top-right", "center", "bottom-left", "bottom-center", "bottom-right"]
        position_names = ["左上角", "上中", "右上角", "居中", "左下角", "下中", "右下角"]
        position_mapping = dict(zip(positions, position_names))
        
        # 使用友好的中文名称显示
        display_values = position_names
        self.position_combo = ttk.Combobox(pos_frame, values=display_values, state="readonly", width=15)
        # 设置默认值
        default_pos = self.position.get()
        if default_pos in position_mapping:
            self.position_combo.set(position_mapping[default_pos])
        else:
            self.position_combo.set("居中")
        self.position_combo.pack(fill=tk.X, pady=(0, 5))
        self.position_combo.bind("<<ComboboxSelected>>", 
                                lambda e: self.position.set(list(position_mapping.keys())[display_values.index(self.position_combo.get())]))
        
        ttk.Label(pos_frame, text="旋转角度:", anchor=tk.W).pack(fill=tk.X, pady=(0, 2))
        rotation_frame = ttk.Frame(pos_frame)
        rotation_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Scale(rotation_frame, from_=0, to=359, variable=self.rotation, 
                 orient=tk.HORIZONTAL, length=150).pack(side=tk.LEFT, padx=5)
        ttk.Label(rotation_frame, textvariable=self.rotation_str, width=3).pack(side=tk.LEFT, padx=5)
        
        # 底部操作按钮
        action_frame = ttk.LabelFrame(self.control_content, text="水印操作", style='Custom.TLabelframe', padding="8")
        action_frame.pack(fill=tk.X, pady=8)
        
        ttk.Button(action_frame, text="添加水印", command=self.apply_watermark, style='Primary.TButton').pack(fill=tk.X, pady=5)
        ttk.Button(action_frame, text="保存图片", command=self.save_image, style='Secondary.TButton').pack(fill=tk.X, pady=5)
        
        # 模板管理
        template_frame = ttk.LabelFrame(self.control_content, text="模板管理", style='Custom.TLabelframe', padding="8")
        template_frame.pack(fill=tk.X, pady=8)
        
        ttk.Button(template_frame, text="保存当前设置为模板", command=self.save_template_dialog).pack(fill=tk.X, pady=3)
        ttk.Button(template_frame, text="应用模板", command=self.apply_template_dialog).pack(fill=tk.X, pady=3)
    
    def bind_events(self):
        """绑定事件处理"""
        # 支持键盘快捷键
        self.root.bind("<Control-o>", lambda e: self.load_image())
        self.root.bind("<Control-s>", lambda e: self.save_image())
        self.root.bind("<Control-q>", lambda e: self.root.quit())
        self.root.bind("<Control-w>", lambda e: self.apply_watermark())
        
        # 绑定缩放变化事件
        self.font_size.trace_add("write", self.update_scale_label)
        self.opacity.trace_add("write", self.update_scale_label)
        self.rotation.trace_add("write", self.update_scale_label)
        self.image_scale.trace_add("write", self.update_scale_label)
        
        # 绑定画布双击事件用于加载图片
        self.canvas.bind("<Double-1>", lambda e: self.load_image())
    
    def update_ui(self):
        """根据水印类型更新UI显示"""
        if self.watermark_type.get() == "text":
            # 文本水印模式
            self.image_frame.pack_forget()
            self.text_frame.pack(fill=tk.X)
            
            # 更新透明度显示
            if hasattr(self, 'opacity_str'):
                self.opacity_str.set(f"{int(self.opacity.get())}")
            
            # 状态栏提示
            if hasattr(self, 'status_text'):
                self.status_text.set("就绪")
                
        else:
            # 图片水印模式
            self.text_frame.pack_forget()
            self.image_frame.pack(fill=tk.X)
            
            # 更新缩放比例显示
            if hasattr(self, 'image_scale_str'):
                self.image_scale_str.set(f"{self.image_scale.get():.1f}")
            
            # 状态栏提示
            if hasattr(self, 'status_text'):
                self.status_text.set("请选择水印图片")
    def update_scale_label(self, *args):
        """更新缩放比例显示"""
        self.image_scale_str.set(f"{self.image_scale.get():.1f}")
        self.font_size_str.set(str(self.font_size.get()))
        self.opacity_str.set(str(self.opacity.get()))
        self.rotation_str.set(str(self.rotation.get()))
    
    def choose_color(self):
        """选择颜色"""
        current_color = self.text_color.get()
        color = colorchooser.askcolor(initialcolor=current_color, title="选择文字颜色")
        if color[1]:  # 如果用户点击了确定
            self.text_color.set(color[1])
    
    def load_image(self):
        """加载图片文件"""
        file_path = filedialog.askopenfilename(
            title="选择图片文件",
            filetypes=[("图片文件", "*.png;*.jpg;*.jpeg;*.bmp;*.gif"), ("所有文件", "*.*")]
        )
        if file_path:
            self.status_text.set(f"正在加载图片: {os.path.basename(file_path)}")
            self.root.update()
            self.load_image_from_path(file_path)
    
    def load_image_from_path(self, file_path):
        """从路径加载图片"""
        try:
            self.original_image = Image.open(file_path)
            self.current_image = self.original_image.copy()
            self.config_manager.add_recent_file(file_path)
            self.display_image()
            self.status_text.set(f"已加载: {os.path.basename(file_path)}")
        except Exception as e:
            messagebox.showerror("错误", f"加载图片失败: {e}")
            self.status_text.set("加载图片失败")
    
    def select_watermark_image(self):
        """选择水印图片"""
        file_path = filedialog.askopenfilename(
            title="选择水印图片",
            filetypes=[("图片文件", "*.png;*.jpg;*.jpeg;*.bmp;*.gif"), ("所有文件", "*.*")]
        )
        if file_path:
            self.watermark_image_path.set(file_path)
            self.status_text.set(f"已选择水印图片: {os.path.basename(file_path)}")
    
    def display_image(self):
        """在画布上显示图片"""
        if self.current_image:
            # 计算缩放比例以适应画布
            canvas_width = self.canvas.winfo_width() or 400
            canvas_height = self.canvas.winfo_height() or 300
            img_width, img_height = self.current_image.size
            
            self.preview_scale = min(canvas_width / img_width, canvas_height / img_height, 1.0)
            new_width = int(img_width * self.preview_scale)
            new_height = int(img_height * self.preview_scale)
            
            # 调整图片大小
            resized_image = self.current_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            self.image_tk = ImageTk.PhotoImage(resized_image)
            
            # 清空画布并显示图片
            self.canvas.delete("all")
            self.canvas.create_image(canvas_width//2, canvas_height//2, image=self.image_tk, anchor=tk.CENTER)
    
    def apply_watermark(self):
        """应用水印到图片"""
        if not self.original_image:
            messagebox.showwarning("警告", "请先加载图片")
            return
        
        self.status_text.set("正在应用水印...")
        self.root.update()
        
        try:
            self.current_image = self.original_image.copy()
            
            if self.watermark_type.get() == "text":
                self.add_text_watermark()
            else:
                self.add_image_watermark()
            
            self.display_image()
            self.status_text.set("水印应用成功")
        except Exception as e:
            messagebox.showerror("错误", f"应用水印失败: {e}")
            self.status_text.set("应用水印失败")
    
    def add_text_watermark(self):
        """添加文本水印"""
        draw = ImageDraw.Draw(self.current_image, 'RGBA')
        text = self.watermark_text.get()
        if not text:
            return
        
        # 尝试使用系统字体
        try:
            font = ImageFont.truetype("simhei.ttf", self.font_size.get())
        except:
            try:
                # 尝试其他常见中文字体
                font = ImageFont.truetype("Arial.ttf", self.font_size.get())
            except:
                # 如果找不到指定字体，使用默认字体
                font = ImageFont.load_default()
        
        # 计算文本大小
        text_bbox = draw.textbbox((0, 0), text, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        
        # 获取图片尺寸
        img_width, img_height = self.current_image.size
        
        # 根据位置设置水印位置
        pos_x, pos_y = 0, 0
        position = self.position.get()
        
        if position == "top-left":
            pos_x, pos_y = 20, 20
        elif position == "top-center":
            pos_x, pos_y = (img_width - text_width) // 2, 20
        elif position == "top-right":
            pos_x, pos_y = img_width - text_width - 20, 20
        elif position == "center":
            pos_x, pos_y = (img_width - text_width) // 2, (img_height - text_height) // 2
        elif position == "bottom-left":
            pos_x, pos_y = 20, img_height - text_height - 20
        elif position == "bottom-center":
            pos_x, pos_y = (img_width - text_width) // 2, img_height - text_height - 20
        elif position == "bottom-right":
            pos_x, pos_y = img_width - text_width - 20, img_height - text_height - 20
        
        # 设置文本颜色和透明度
        color = self.text_color.get()
        # 解析颜色值
        r = int(color[1:3], 16)
        g = int(color[3:5], 16)
        b = int(color[5:7], 16)
        a = self.opacity.get()
        
        # 如果需要旋转
        if self.rotation.get() != 0:
            # 创建一个新的透明图像用于旋转
            temp_img = Image.new('RGBA', (text_width + 40, text_height + 40), (255, 255, 255, 0))
            temp_draw = ImageDraw.Draw(temp_img)
            temp_draw.text((20, 20), text, font=font, fill=(r, g, b, a))
            
            # 旋转图像
            rotated_img = temp_img.rotate(self.rotation.get(), expand=1)
            
            # 计算旋转后的位置
            rot_width, rot_height = rotated_img.size
            rot_pos_x = pos_x - (rot_width - text_width) // 2
            rot_pos_y = pos_y - (rot_height - text_height) // 2
            
            # 粘贴到原图
            self.current_image.paste(rotated_img, (rot_pos_x, rot_pos_y), rotated_img)
        else:
            # 直接绘制文本
            draw.text((pos_x, pos_y), text, font=font, fill=(r, g, b, a))
    
    def add_image_watermark(self):
        """添加图片水印"""
        watermark_path = self.watermark_image_path.get()
        if not watermark_path or not os.path.exists(watermark_path):
            messagebox.showwarning("警告", "请先选择有效的水印图片")
            return
        
        try:
            # 打开水印图片
            watermark = Image.open(watermark_path)
            
            # 如果水印图片没有Alpha通道，添加一个
            if watermark.mode != 'RGBA':
                watermark = watermark.convert('RGBA')
            
            # 获取原始尺寸
            img_width, img_height = self.current_image.size
            wm_width, wm_height = watermark.size
            
            # 应用缩放
            scale = self.image_scale.get()
            new_wm_width = int(wm_width * scale)
            new_wm_height = int(wm_height * scale)
            watermark = watermark.resize((new_wm_width, new_wm_height), Image.Resampling.LANCZOS)
            
            # 调整透明度
            r, g, b, a = watermark.split()
            a = a.point(lambda x: int(x * (self.opacity.get() / 255)))
            watermark.putalpha(a)
            
            # 根据位置设置水印位置
            pos_x, pos_y = 0, 0
            position = self.position.get()
            wm_width, wm_height = watermark.size
            
            if position == "top-left":
                pos_x, pos_y = 20, 20
            elif position == "top-center":
                pos_x, pos_y = (img_width - wm_width) // 2, 20
            elif position == "top-right":
                pos_x, pos_y = img_width - wm_width - 20, 20
            elif position == "center":
                pos_x, pos_y = (img_width - wm_width) // 2, (img_height - wm_height) // 2
            elif position == "bottom-left":
                pos_x, pos_y = 20, img_height - wm_height - 20
            elif position == "bottom-center":
                pos_x, pos_y = (img_width - wm_width) // 2, img_height - wm_height - 20
            elif position == "bottom-right":
                pos_x, pos_y = img_width - wm_width - 20, img_height - wm_height - 20
            
            # 如果需要旋转
            if self.rotation.get() != 0:
                watermark = watermark.rotate(self.rotation.get(), expand=1)
                # 重新计算位置
                rot_width, rot_height = watermark.size
                pos_x = pos_x - (rot_width - wm_width) // 2
                pos_y = pos_y - (rot_height - wm_height) // 2
            
            # 粘贴水印到原图
            self.current_image.paste(watermark, (pos_x, pos_y), watermark)
        except Exception as e:
            raise Exception(f"添加图片水印失败: {e}")
    
    def save_image(self):
        """保存带水印的图片"""
        if not self.current_image:
            messagebox.showwarning("警告", "没有图片可保存")
            return
        
        # 设置默认文件名
        default_filename = f"watermarked_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        file_path = filedialog.asksaveasfilename(
            title="保存图片",
            defaultextension=".png",
            initialfile=default_filename,
            filetypes=[
                ("PNG图片", "*.png"),
                ("JPEG图片", "*.jpg"),
                ("BMP图片", "*.bmp"),
                ("GIF图片", "*.gif"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.status_text.set(f"正在保存图片到: {os.path.basename(file_path)}")
                self.root.update()
                
                # 如果保存为JPEG，需要转换模式
                if file_path.lower().endswith('.jpg') or file_path.lower().endswith('.jpeg'):
                    if self.current_image.mode == 'RGBA':
                        # 创建白色背景
                        background = Image.new('RGB', self.current_image.size, (255, 255, 255))
                        background.paste(self.current_image, mask=self.current_image.split()[3])
                        background.save(file_path, quality=95)
                    else:
                        self.current_image.save(file_path, quality=95)
                else:
                    self.current_image.save(file_path)
                
                self.status_text.set(f"图片已保存至: {os.path.basename(file_path)}")
                messagebox.showinfo("成功", f"图片已保存至:\n{file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"保存图片失败: {e}")
                self.status_text.set("保存图片失败")
    
    def save_template_dialog(self):
        """保存模板对话框"""
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("保存模板")
        dialog.geometry("350x180")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg="#f0f0f0")
        
        # 设置对话框样式
        style = ttk.Style()
        style.configure('Dialog.TLabel', font=('微软雅黑', 10))
        style.configure('Dialog.TButton', padding=(10, 5))
        
        # 对话框内容
        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="模板名称:", style='Dialog.TLabel').pack(anchor=tk.W, pady=10)
        name_var = tk.StringVar()
        name_entry = ttk.Entry(main_frame, textvariable=name_var, font=('微软雅黑', 10))
        name_entry.pack(fill=tk.X, pady=5, ipady=3)
        name_entry.focus()
        
        # 保存按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=15)
        
        def save_template():
            name = name_var.get().strip()
            if not name:
                messagebox.showwarning("警告", "模板名称不能为空")
                return
            
            # 收集当前设置
            template_data = {
                "watermark_type": self.watermark_type.get(),
                "watermark_text": self.watermark_text.get(),
                "font_size": self.font_size.get(),
                "text_color": self.text_color.get(),
                "opacity": self.opacity.get(),
                "position": self.position.get(),
                "rotation": self.rotation.get(),
                "watermark_image_path": self.watermark_image_path.get(),
                "image_scale": self.image_scale.get()
            }
            
            if self.template_manager.save_template(name, template_data):
                messagebox.showinfo("成功", "模板保存成功")
                dialog.destroy()
            else:
                messagebox.showerror("错误", "模板保存失败")
        
        ttk.Button(button_frame, text="保存", command=save_template, style='Primary.TButton').pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="取消", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
        
        # 绑定回车键
        dialog.bind("<Return>", lambda e: save_template())
    
    def apply_template_dialog(self):
        """应用模板对话框"""
        templates = self.template_manager.get_template_list()
        if not templates:
            messagebox.showinfo("信息", "暂无保存的模板")
            return
        
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("选择模板")
        dialog.geometry("350x400")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg="#f0f0f0")
        
        # 对话框内容
        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="选择模板:", font=('微软雅黑', 10)).pack(anchor=tk.W, pady=10)
        
        # 创建滚动区域
        scroll_frame = ttk.Frame(main_frame)
        scroll_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建列表框和滚动条
        y_scrollbar = ttk.Scrollbar(scroll_frame, orient=tk.VERTICAL)
        template_listbox = tk.Listbox(scroll_frame, yscrollcommand=y_scrollbar.set, 
                                    font=('微软雅黑', 10), selectbackground='#4a7abc', 
                                    selectforeground='white', activestyle='none', 
                                    bd=0, highlightthickness=0)
        y_scrollbar.config(command=template_listbox.yview)
        
        # 放置列表框和滚动条
        template_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        y_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 添加模板到列表
        for template in templates:
            template_listbox.insert(tk.END, template)
        
        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=15)
        
        def apply_selected_template():
            selection = template_listbox.curselection()
            if not selection:
                messagebox.showwarning("警告", "请选择一个模板")
                return
            
            template_name = template_listbox.get(selection[0])
            self.status_text.set(f"正在应用模板: {template_name}")
            self.root.update()
            
            template_data = self.template_manager.load_template(template_name)
            
            if template_data:
                # 应用模板设置
                self.watermark_type.set(template_data.get("watermark_type", "text"))
                self.watermark_text.set(template_data.get("watermark_text", "水印文本"))
                self.font_size.set(template_data.get("font_size", 32))
                self.text_color.set(template_data.get("text_color", "#000000"))
                self.opacity.set(template_data.get("opacity", 128))
                self.position.set(template_data.get("position", "center"))
                self.rotation.set(template_data.get("rotation", 0))
                self.watermark_image_path.set(template_data.get("watermark_image_path", ""))
                self.image_scale.set(template_data.get("image_scale", 1.0))
                
                # 更新UI
                self.update_ui()
                self.update_scale_label()
                
                # 如果有图片，自动应用水印
                if self.original_image:
                    self.apply_watermark()
                
                self.status_text.set(f"模板应用成功: {template_name}")
                dialog.destroy()
            else:
                messagebox.showerror("错误", "加载模板失败")
                self.status_text.set("加载模板失败")
        
        ttk.Button(button_frame, text="应用", command=apply_selected_template, style='Primary.TButton').pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="取消", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
        
        # 绑定双击事件
        template_listbox.bind("<Double-1>", lambda e: apply_selected_template())
        
        # 绑定回车键
        dialog.bind("<Return>", lambda e: apply_selected_template())
    
    def show_about_dialog(self):
        """显示关于对话框"""
        about_text = "高级水印工具 v1.0\n\n" \
                   "一个专业的图片水印添加工具，支持文本水印和图片水印，" \
                   "提供丰富的水印设置选项和模板管理功能。\n\n" \
                   "使用说明：\n" \
                   "1. 选择图片 - 导入需要添加水印的图片\n" \
                   "2. 设置水印参数 - 选择水印类型和相关设置\n" \
                   "3. 添加水印 - 应用水印到图片\n" \
                   "4. 保存图片 - 导出带水印的图片\n\n" \
                   "快捷键：\n" \
                   "Ctrl+O - 打开图片\n" \
                   "Ctrl+S - 保存图片\n" \
                   "Ctrl+W - 应用水印\n" \
                   "Ctrl+Q - 退出程序"
        
        messagebox.showinfo("关于", about_text)

if __name__ == "__main__":
    # 确保中文显示正常
    root = tk.Tk()
    
    # 设置应用图标（如果有）
    # 可以添加一个iconbitmap调用，但需要一个.ico文件
    
    # 创建应用
    app = WatermarkApp(root)
    
    # 窗口大小改变时重新显示图片
    def on_resize(event):
        # 添加延迟，避免频繁更新
        app.root.after(100, app.display_image)
    
    root.bind("<Configure>", on_resize)
    
    # 运行主循环
    root.mainloop()