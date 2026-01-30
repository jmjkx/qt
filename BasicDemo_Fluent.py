# -*- coding: utf-8 -*-
import sys
sys.path.append("../../MvImport")
from PyQt5.QtWidgets import QApplication, QMessageBox, QWidget, QVBoxLayout, QHBoxLayout
from PyQt5.QtCore import Qt
from qfluentwidgets import (FluentWindow, NavigationItemPosition, PushButton, ComboBox,
                            LineEdit, CardWidget, PrimaryPushButton, StrongBodyLabel,
                            BodyLabel, SubtitleLabel, ImageLabel, SegmentedWidget,
                            RadioButton, ToolButton, FluentIcon, InfoBar, InfoBarPosition)
from qfluentwidgets.common import setTheme, Theme
from CamOperation_class import CameraOperation
from MvCameraControl_class import *
from MvErrorDefine_const import *
from CameraParams_header import *
from ctypes import *
import ctypes


class CameraInterface(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.initVariables()
        self.connectSignals()

    def initVariables(self):
        self.deviceList = MV_CC_DEVICE_INFO_LIST()
        self.cam = MvCamera()
        self.nSelCamIndex = 0
        self.obj_cam_operation = None
        self.isOpen = False
        self.isGrabbing = False
        self.isCalibMode = True

    def initUI(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(20)

        # 标题
        title = SubtitleLabel("海康威视相机控制", self)
        layout.addWidget(title)

        # 设备显示区域
        self.displayCard = CardWidget(self)
        displayLayout = QVBoxLayout(self.displayCard)
        
        self.displayWidget = QWidget(self.displayCard)
        self.displayWidget.setMinimumSize(511, 401)
        displayLayout.addWidget(self.displayWidget)
        
        layout.addWidget(self.displayCard)

        # 设备选择卡片
        deviceCard = CardWidget(self)
        deviceLayout = QVBoxLayout(deviceCard)
        
        deviceLabel = StrongBodyLabel("选择设备", deviceCard)
        self.comboDevices = ComboBox(deviceCard)
        deviceLayout.addWidget(deviceLabel)
        deviceLayout.addWidget(self.comboDevices)
        
        btnLayout = QHBoxLayout()
        self.btnEnum = PrimaryPushButton("查找设备", deviceCard)
        btnLayout.addWidget(self.btnEnum)
        deviceLayout.addLayout(btnLayout)
        
        layout.addWidget(deviceCard)

        # 操作按钮卡片
        controlCard = CardWidget(self)
        controlLayout = QVBoxLayout(controlCard)
        
        controlLabel = StrongBodyLabel("设备控制", controlCard)
        controlLayout.addWidget(controlLabel)
        
        btnGrid = QHBoxLayout()
        self.btnOpen = PrimaryPushButton("打开设备", controlCard)
        self.btnClose = PushButton("关闭设备", controlCard)
        self.btnClose.setEnabled(False)
        btnGrid.addWidget(self.btnOpen)
        btnGrid.addWidget(self.btnClose)
        controlLayout.addLayout(btnGrid)
        
        layout.addWidget(controlCard)

        # 采集控制卡片
        grabCard = CardWidget(self)
        grabLayout = QVBoxLayout(grabCard)
        
        grabLabel = StrongBodyLabel("图像采集", grabCard)
        grabLayout.addWidget(grabLabel)
        
        # 触发模式选择
        modeLayout = QHBoxLayout()
        self.radioContinue = RadioButton("连续模式", grabCard)
        self.radioContinue.setChecked(True)
        self.radioTrigger = RadioButton("触发模式", grabCard)
        modeLayout.addWidget(self.radioContinue)
        modeLayout.addWidget(self.radioTrigger)
        grabLayout.addLayout(modeLayout)
        
        # 采集按钮
        grabBtnLayout = QHBoxLayout()
        self.btnStart = PrimaryPushButton("开始采集", grabCard)
        self.btnStart.setEnabled(False)
        self.btnStop = PushButton("停止采集", grabCard)
        self.btnStop.setEnabled(False)
        grabBtnLayout.addWidget(self.btnStart)
        grabBtnLayout.addWidget(self.btnStop)
        grabLayout.addLayout(grabBtnLayout)
        
        # 软触发按钮
        self.btnSoftwareTrigger = PushButton("软触发一次", grabCard)
        self.btnSoftwareTrigger.setEnabled(False)
        grabLayout.addWidget(self.btnSoftwareTrigger)
        
        # 保存图像按钮
        self.btnSaveImage = PushButton("保存图像", grabCard)
        self.btnSaveImage.setEnabled(False)
        grabLayout.addWidget(self.btnSaveImage)
        
        layout.addWidget(grabCard)

        # 参数设置卡片
        paramCard = CardWidget(self)
        paramLayout = QVBoxLayout(paramCard)
        
        paramLabel = StrongBodyLabel("相机参数", paramCard)
        paramLayout.addWidget(paramLabel)
        
        # 曝光时间
        exposureLayout = QHBoxLayout()
        exposureLabel = BodyLabel("曝光时间:", paramCard)
        self.edtExposureTime = LineEdit(paramCard)
        self.edtExposureTime.setPlaceholderText("请输入曝光时间")
        exposureLayout.addWidget(exposureLabel)
        exposureLayout.addWidget(self.edtExposureTime)
        paramLayout.addLayout(exposureLayout)
        
        # 增益
        gainLayout = QHBoxLayout()
        gainLabel = BodyLabel("增益:", paramCard)
        self.edtGain = LineEdit(paramCard)
        self.edtGain.setPlaceholderText("请输入增益值")
        gainLayout.addWidget(gainLabel)
        gainLayout.addWidget(self.edtGain)
        paramLayout.addLayout(gainLayout)
        
        # 帧率
        frameRateLayout = QHBoxLayout()
        frameRateLabel = BodyLabel("帧率:", paramCard)
        self.edtFrameRate = LineEdit(paramCard)
        self.edtFrameRate.setPlaceholderText("请输入帧率")
        frameRateLayout.addWidget(frameRateLabel)
        frameRateLayout.addWidget(self.edtFrameRate)
        paramLayout.addLayout(frameRateLayout)
        
        # 获取/设置参数按钮
        paramBtnLayout = QHBoxLayout()
        self.btnGetParam = PrimaryPushButton("获取参数", paramCard)
        self.btnSetParam = PushButton("设置参数", paramCard)
        paramBtnLayout.addWidget(self.btnGetParam)
        paramBtnLayout.addWidget(self.btnSetParam)
        paramLayout.addLayout(paramBtnLayout)
        
        layout.addWidget(paramCard)
        
        layout.addStretch()

    def connectSignals(self):
        self.btnEnum.clicked.connect(self.enum_devices)
        self.btnOpen.clicked.connect(self.open_device)
        self.btnClose.clicked.connect(self.close_device)
        self.btnStart.clicked.connect(self.start_grabbing)
        self.btnStop.clicked.connect(self.stop_grabbing)
        self.btnSoftwareTrigger.clicked.connect(self.trigger_once)
        self.radioContinue.clicked.connect(self.set_continue_mode)
        self.radioTrigger.clicked.connect(self.set_software_trigger_mode)
        self.btnGetParam.clicked.connect(self.get_param)
        self.btnSetParam.clicked.connect(self.set_param)
        self.btnSaveImage.clicked.connect(self.save_bmp)

    def showInfoBar(self, title, content, isError=False):
        """显示信息提示条"""
        if isError:
            InfoBar.error(
                title=title,
                content=content,
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=5000,
                parent=self
            )
        else:
            InfoBar.success(
                title=title,
                content=content,
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=3000,
                parent=self
            )

    def TxtWrapBy(self, start_str, end, all):
        start = all.find(start_str)
        if start >= 0:
            start += len(start_str)
            end = all.find(end, start)
            if end >= 0:
                return all[start:end].strip()

    def ToHexStr(self, num):
        chaDic = {10: 'a', 11: 'b', 12: 'c', 13: 'd', 14: 'e', 15: 'f'}
        hexStr = ""
        if num < 0:
            num = num + 2 ** 32
        while num >= 16:
            digit = num % 16
            hexStr = chaDic.get(digit, str(digit)) + hexStr
            num //= 16
        hexStr = chaDic.get(num, str(num)) + hexStr
        return hexStr

    def decoding_char(self, ctypes_char_array):
        """安全地从 ctypes 字符数组中解码出字符串"""
        byte_str = memoryview(ctypes_char_array).tobytes()
        null_index = byte_str.find(b'\x00')
        if null_index != -1:
            byte_str = byte_str[:null_index]
        for encoding in ['gbk', 'utf-8', 'latin-1']:
            try:
                return byte_str.decode(encoding)
            except UnicodeDecodeError:
                continue
        return byte_str.decode('latin-1', errors='replace')

    def enum_devices(self):
        self.deviceList = MV_CC_DEVICE_INFO_LIST()
        n_layer_type = (MV_GIGE_DEVICE | MV_USB_DEVICE | MV_GENTL_CAMERALINK_DEVICE
                        | MV_GENTL_CXP_DEVICE | MV_GENTL_XOF_DEVICE)
        ret = MvCamera.MV_CC_EnumDevices(n_layer_type, self.deviceList)
        if ret != 0:
            strError = "Enum devices fail! ret = :" + self.ToHexStr(ret)
            self.showInfoBar("错误", strError, isError=True)
            return ret

        if self.deviceList.nDeviceNum == 0:
            self.showInfoBar("提示", "未发现设备", isError=True)
            return ret
        print("Find %d devices!" % self.deviceList.nDeviceNum)

        devList = []
        for i in range(0, self.deviceList.nDeviceNum):
            mvcc_dev_info = cast(self.deviceList.pDeviceInfo[i], POINTER(MV_CC_DEVICE_INFO)).contents
            if mvcc_dev_info.nTLayerType == MV_GIGE_DEVICE or mvcc_dev_info.nTLayerType == MV_GENTL_GIGE_DEVICE:
                user_defined_name = self.decoding_char(mvcc_dev_info.SpecialInfo.stGigEInfo.chUserDefinedName)
                model_name = self.decoding_char(mvcc_dev_info.SpecialInfo.stGigEInfo.chModelName)
                nip1 = ((mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0xff000000) >> 24)
                nip2 = ((mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x00ff0000) >> 16)
                nip3 = ((mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x0000ff00) >> 8)
                nip4 = (mvcc_dev_info.SpecialInfo.stGigEInfo.nCurrentIp & 0x000000ff)
                devList.append(
                    "[" + str(i) + "]GigE: " + user_defined_name + " " + model_name + "(" + str(nip1) + "." + str(
                        nip2) + "." + str(nip3) + "." + str(nip4) + ")")
            elif mvcc_dev_info.nTLayerType == MV_USB_DEVICE:
                user_defined_name = self.decoding_char(mvcc_dev_info.SpecialInfo.stUsb3VInfo.chUserDefinedName)
                model_name = self.decoding_char(mvcc_dev_info.SpecialInfo.stUsb3VInfo.chModelName)
                strSerialNumber = ""
                for per in mvcc_dev_info.SpecialInfo.stUsb3VInfo.chSerialNumber:
                    if per == 0:
                        break
                    strSerialNumber = strSerialNumber + chr(per)
                devList.append("[" + str(i) + "]USB: " + user_defined_name + " " + model_name
                               + "(" + str(strSerialNumber) + ")")

        self.comboDevices.clear()
        self.comboDevices.addItems(devList)
        self.comboDevices.setCurrentIndex(0)
        self.showInfoBar("成功", f"发现 {self.deviceList.nDeviceNum} 个设备")

    def open_device(self):
        if self.isOpen:
            self.showInfoBar("错误", "相机正在运行", isError=True)
            return MV_E_CALLORDER

        self.nSelCamIndex = self.comboDevices.currentIndex()
        if self.nSelCamIndex < 0:
            self.showInfoBar("错误", "请选择相机", isError=True)
            return MV_E_CALLORDER

        self.obj_cam_operation = CameraOperation(self.cam, self.deviceList, self.nSelCamIndex)
        ret = self.obj_cam_operation.Open_device()
        if 0 != ret:
            strError = "Open device failed ret:" + self.ToHexStr(ret)
            self.showInfoBar("错误", strError, isError=True)
            self.isOpen = False
        else:
            self.set_continue_mode()
            self.get_param()
            self.isOpen = True
            self.enable_controls()
            self.showInfoBar("成功", "设备已打开")

    def start_grabbing(self):
        ret = self.obj_cam_operation.Start_grabbing(int(self.displayWidget.winId()))
        if ret != 0:
            strError = "Start grabbing failed ret:" + self.ToHexStr(ret)
            self.showInfoBar("错误", strError, isError=True)
        else:
            self.isGrabbing = True
            self.enable_controls()
            self.showInfoBar("成功", "开始采集")

    def stop_grabbing(self):
        ret = self.obj_cam_operation.Stop_grabbing()
        if ret != 0:
            strError = "Stop grabbing failed ret:" + self.ToHexStr(ret)
            self.showInfoBar("错误", strError, isError=True)
        else:
            self.isGrabbing = False
            self.enable_controls()
            self.showInfoBar("成功", "停止采集")

    def close_device(self):
        if self.isOpen:
            self.obj_cam_operation.Close_device()
            self.isOpen = False

        self.isGrabbing = False
        self.enable_controls()
        self.showInfoBar("成功", "设备已关闭")

    def set_continue_mode(self):
        ret = self.obj_cam_operation.Set_trigger_mode(False)
        if ret != 0:
            strError = "Set continue mode failed ret:" + self.ToHexStr(ret)
            self.showInfoBar("错误", strError, isError=True)
        else:
            self.radioContinue.setChecked(True)
            self.radioTrigger.setChecked(False)
            self.btnSoftwareTrigger.setEnabled(False)

    def set_software_trigger_mode(self):
        ret = self.obj_cam_operation.Set_trigger_mode(True)
        if ret != 0:
            strError = "Set trigger mode failed ret:" + self.ToHexStr(ret)
            self.showInfoBar("错误", strError, isError=True)
        else:
            self.radioContinue.setChecked(False)
            self.radioTrigger.setChecked(True)
            self.btnSoftwareTrigger.setEnabled(self.isGrabbing)

    def trigger_once(self):
        ret = self.obj_cam_operation.Trigger_once()
        if ret != 0:
            strError = "TriggerSoftware failed ret:" + self.ToHexStr(ret)
            self.showInfoBar("错误", strError, isError=True)

    def save_bmp(self):
        ret = self.obj_cam_operation.Save_Bmp()
        if ret != MV_OK:
            strError = "Save BMP failed ret:" + self.ToHexStr(ret)
            self.showInfoBar("错误", strError, isError=True)
        else:
            print("Save image success")
            self.showInfoBar("成功", "图像已保存")

    def is_float(self, str_val):
        try:
            float(str_val)
            return True
        except ValueError:
            return False

    def get_param(self):
        ret = self.obj_cam_operation.Get_parameter()
        if ret != MV_OK:
            strError = "Get param failed ret:" + self.ToHexStr(ret)
            self.showInfoBar("错误", strError, isError=True)
        else:
            self.edtExposureTime.setText("{0:.2f}".format(self.obj_cam_operation.exposure_time))
            self.edtGain.setText("{0:.2f}".format(self.obj_cam_operation.gain))
            self.edtFrameRate.setText("{0:.2f}".format(self.obj_cam_operation.frame_rate))

    def set_param(self):
        frame_rate = self.edtFrameRate.text()
        exposure = self.edtExposureTime.text()
        gain = self.edtGain.text()

        if not self.is_float(frame_rate) or not self.is_float(exposure) or not self.is_float(gain):
            strError = "Set param failed ret:" + self.ToHexStr(MV_E_PARAMETER)
            self.showInfoBar("错误", "参数格式错误", isError=True)
            return MV_E_PARAMETER

        ret = self.obj_cam_operation.Set_parameter(frame_rate, exposure, gain)
        if ret != MV_OK:
            strError = "Set param failed ret:" + self.ToHexStr(ret)
            self.showInfoBar("错误", strError, isError=True)
        else:
            self.showInfoBar("成功", "参数已设置")

        return MV_OK

    def enable_controls(self):
        # 设置按钮状态
        self.btnOpen.setEnabled(not self.isOpen)
        self.btnClose.setEnabled(self.isOpen)
        self.btnStart.setEnabled(self.isOpen and (not self.isGrabbing))
        self.btnStop.setEnabled(self.isOpen and self.isGrabbing)
        self.btnSoftwareTrigger.setEnabled(self.isGrabbing and self.radioTrigger.isChecked())
        self.btnSaveImage.setEnabled(self.isOpen and self.isGrabbing)


class MainWindow(FluentWindow):
    def __init__(self):
        super().__init__()
        self.createInterface()

    def createInterface(self):
        self.cameraInterface = CameraInterface()
        self.cameraInterface.setObjectName('cameraInterface')
        self.addSubInterface(
            self.cameraInterface,
            FluentIcon.CAMERA,
            "相机控制",
            NavigationItemPosition.TOP
        )


if __name__ == "__main__":
    # 初始化SDK
    MvCamera.MV_CC_Initialize()

    app = QApplication(sys.argv)
    
    # 设置主题 (可选)
    setTheme(Theme.AUTO)
    
    window = MainWindow()
    window.setWindowTitle("海康威视相机控制 - Fluent Design")
    window.resize(900, 700)
    window.show()

    app.exec_()

    # 关闭设备
    if hasattr(window, 'cameraInterface') and window.cameraInterface.isOpen:
        window.cameraInterface.close_device()

    # 反初始化SDK
    MvCamera.MV_CC_Finalize()

    sys.exit()
