#!/usr/bin/env python3
# -*-coding:utf8-*-

import time

from .serial_encapsulation import C_SerialEncapsulation

from .crc_check import C_CRC

from typing_extensions import Literal

class DealDataBase():

    def __init__(self, id:int, config:dict={}) -> None:
        self.sensor_serial = C_SerialEncapsulation()
        self.__config = config
        super().__init__()
    
    def GetPortJsonConfig(self):
        return self.__config
    def GetWorkablePort(self):
        return self.sensor_serial.Print_Used_Com()
    # 处理发送数据，主要是crc计算
    def DealSendData(self, tx_list:list, crc_data_len:int, crc_flag:bool=True):
        '''
        处理发送数据，主要是crc计算
        '''
        # 获取要发送的列表
        tx_data = tx_list
        # 如果需要进行crc校验的话
        if(crc_flag):
            # 如果发送的列表长度大于等于要计算的crc索引长度，将发送列表截取到crc索引长度
            if(len(tx_list) >= crc_data_len):
                tx_data = tx_list[:crc_data_len]
            # 如果发送的列表长度小于要计算的crc索引长度，抛出异常
            else:
                raise IndexError("待计算CRC数据的长度小于CRC索引长度")
            # 使用MODBUS规定的CRC16校验
            crc16 = C_CRC().CalCRC16(tx_data, crc_data_len, 0x8005, 0xFFFF, True, 0x0000)
            # 将crc16校验值结果分割成高位和低位存在列表中
            crc16 = C_CRC().CrcSplit(16, "int", crc16)
            # 在发送数据后增加
            tx_data.append(crc16[0])
            tx_data.append(crc16[1])
        return tx_data
    def __ReceiveAndSendSensorData(self, txdata:list, port_name=None, data_length:int=-2, wait_time:int = 0):
        '''
        串口收发，发送一帧消息后立刻接收
        '''
        # 配置串口参数
        if(port_name == None):
            self.sensor_serial.PortParamConfig(json_data = self.__config)
        else: self.sensor_serial.PortParamConfig(port_name, self.__config)
        rxdata = []
        # 打开串口，打开失败就直接返回空列表
        if(self.sensor_serial.PortOpen()):
            # 串口发送
            self.sensor_serial.PortSendListData(txdata, auto_open=False)
            if(wait_time > 0):
                time.sleep(wait_time)
            # print(txdata)
            # 串口接收
            rxdata = self.sensor_serial.PortReadContinuousData(auto_open=False, data_len=data_length)
            # print(rxdata)
            # rxdata = self.sensor_serial.PortReadAllData(auto_open=False)
            # rxdata = self.sensor_serial.PortReadSizeData(auto_open=False)
            # self.sensor_serial.PortClose()
        return rxdata
    
    def DealAllData(self, tx_list:list, crc_data_len:int, crc_flag:bool=True, port_name=None, rxdata_len:int=-2, wait_time:int = 0):
        '''
        处理接收到的传感器数据，数据通过了CRC就会返回列表
        '''
        # 调用类内发送数据处理函数
        txdata = self.DealSendData(tx_list, crc_data_len, crc_flag)
        # print("------------")
        # print("1111=======22222",txdata)
        # 调用类内收发数据函数
        # b = time.time()
        if(port_name == None):
            rxdata = self.__ReceiveAndSendSensorData(txdata, rxdata_len, wait_time)
        else: rxdata = self.__ReceiveAndSendSensorData(txdata, port_name, rxdata_len, wait_time)
        # print(rxdata)
        # print("2==========",time.time() - b)
        # if(rxdata[1] == 6):
        #     print("-----",rxdata)
        rxlist = rxdata
        length = len(rxlist)
        # print(rxlist)
        # 如果接收到的列表不为空列表
        if(length > 2):
            # 计算接收消息的crc
            crc16 = C_CRC().CalCRC16(rxlist, length-2, 0x8005, 0xFFFF, True, 0x0000)
            crc16 = C_CRC().CrcSplit(16, "int", crc16)
            # 将计算的与接收到的进行校验
            if(crc16[1] == rxlist[-1] and crc16[0] == rxlist[-2]):
                # if(rxdata[1] == 6):
                #     print("++++++++++++++",rxlist)
                # 问讯应答帧
                if(rxlist[1] == 0x03):
                    # 第3位为数据长度位
                    data_len = rxlist[2]
                    rxlist = rxlist[3:3+(data_len)]
                    return rxlist
            else: 
                pass


class DHAG95Driver():
    def __init__(self, 
                 id:int, 
                 port_name:str, 
                 baudrate:int,
                 data_timeout:float,
                 ignore_port:str=None) -> None:
        super().__init__()
        self.__id = id
        config = {
            "portName": port_name,
            "baudRate": baudrate,
            "timeout":data_timeout,
            "dataFormat":"hex"
        }
        self.__deal_data = DealDataBase(id, config)
        self.config = self.__deal_data.GetPortJsonConfig()
        if port_name is None:
            self.__port_name = self.JudgeCurrentPort(ignore_port)
        else: self.__port_name = port_name
        print("------self.__port_name-------",self.__port_name)
    
    def JudgeCurrentPort(self, ignore_port:str=None):
        workable_port_list = DealDataBase(self.__id).GetWorkablePort()
        print(workable_port_list)
        print("即将寻找设备 ",self.__id)
        is_cur_port = False
        if(len(workable_port_list)!=0):
            for l in workable_port_list :
                if(l[:11] == '/dev/ttyUSB' and l!=ignore_port):
                    print("--------", self.__id,"--",l)
                    if(self.__deal_data.sensor_serial.is_serial_port_available(l)):
                        for i in range(10):
                            time.sleep(0.2)
                            txlist = [self.__id, 0x03, 0x02, 0x00, 0x00, 0x01]
                            rxdata = self.__deal_data.DealAllData(txlist, 6, True, l, 2)
                            print("----", self.__id,"--",rxdata)
                            if(rxdata is not None and len(rxdata)==2):
                                is_cur_port = True
                            if(is_cur_port == True):
                                # print(rxdata)
                                print("找到设备",self.__id,",端口名为", l)
                                return l
                    else: print("无法打开串口")
            print("未找到设备",self.__id,)
            exit(0)
    
    def init_gripper(self, mode:Literal[0x01, 0xA5]):
        '''
        0x01：回零位（找单向位置）；
        0xA5: 重新标定
        '''
        if mode not in [0x01, 0xA5]:
            raise ValueError("mode must be one of [0x01, 0xA5]")
        txlist = [self.__id, 0x06, 0x01, 0x00, 0x00, mode] 
        rxdata =  self.__deal_data.DealAllData(txlist, 6, True, self.__port_name)
        return rxdata

    def read_init_gripper(self):
        txlist = [self.__id, 0x03, 0x01, 0x00, 0x00, 0x00 ,0x01]
        rxdata =  self.__deal_data.DealAllData(txlist, 6, True, self.__port_name)
        result = self.convert_to_valid_16bit(rxdata)
        return result

    def ctrl_pos(self, pos:int):
        gripper_pos = pos
        if(pos > 1000): gripper_pos = 1000
        elif(pos < 0): gripper_pos = 0
        gripper_pos_list = []
        gripper_pos_list.append(((gripper_pos&0xFF00)>>8)&0xFF)
        gripper_pos_list.append(((gripper_pos&0x00FF)&0xFF))
        txlist = [self.__id, 0x06, 0x01, 0x03] + gripper_pos_list 
        rxdata =  self.__deal_data.DealAllData(txlist, 6, True, self.__port_name)
        return rxdata
    
    def read_ctrl_pos(self):
        txlist = [self.__id, 0x03, 0x01, 0x03, 0x00, 0x01]
        rxdata =  self.__deal_data.DealAllData(txlist, 6, True, self.__port_name)
        result = self.convert_to_valid_16bit(rxdata)
        return result
    
    def set_speed(self, speed:int):
        gripper_speed = speed
        if(speed > 100): gripper_speed = 100
        elif(speed < 1): gripper_speed = 1
        gripper_speed_list = []
        gripper_speed_list.append(((gripper_speed&0xFF00)>>8)&0xFF)
        gripper_speed_list.append(((gripper_speed&0x00FF)&0xFF))
        txlist = [self.__id, 0x06, 0x01, 0x04] + gripper_speed_list 
        rxdata =  self.__deal_data.DealAllData(txlist, 6, True, self.__port_name)
        return rxdata
    
    def read_set_speed(self):
        txlist = [self.__id, 0x03, 0x01, 0x04, 0x00, 0x01]
        rxdata =  self.__deal_data.DealAllData(txlist, 6, True, self.__port_name)
        result = self.convert_to_valid_16bit(rxdata)
        return result

    def set_force(self, force:int):
        gripper_force = force
        if(force > 100): gripper_force = 100
        elif(force < 20): gripper_force = 20
        gripper_force_list = []
        gripper_force_list.append(((gripper_force&0xFF00)>>8)&0xFF)
        gripper_force_list.append(((gripper_force&0x00FF)&0xFF))
        txlist = [self.__id, 0x06, 0x01, 0x01] + gripper_force_list 
        rxdata =  self.__deal_data.DealAllData(txlist, 6, True, self.__port_name)
        return rxdata

    def read_set_force(self):
        txlist = [self.__id, 0x03, 0x01, 0x01, 0x00, 0x01]
        rxdata =  self.__deal_data.DealAllData(txlist, 6, True, self.__port_name)
        result = self.convert_to_valid_16bit(rxdata)
        return result

    def read_init_status_feedback(self):
        txlist = [self.__id, 0x03, 0x02, 0x00, 0x00, 0x01]
        rxdata =  self.__deal_data.DealAllData(txlist, 6, True, self.__port_name)
        result = self.convert_to_valid_16bit(rxdata)
        return result
    
    def read_clamp_status(self):
        txlist = [self.__id, 0x03, 0x02, 0x01, 0x00, 0x01]
        rxdata =  self.__deal_data.DealAllData(txlist, 6, True, self.__port_name)
        result = self.convert_to_valid_16bit(rxdata)
        return result
    
    def read_pos(self):
        txlist = [self.__id, 0x03, 0x02, 0x02, 0x00, 0x01]
        rxdata =  self.__deal_data.DealAllData(txlist, 6, True, self.__port_name)
        result = self.convert_to_valid_16bit(rxdata)
        return result

    def convert_to_valid_16bit(self, data:list):
        if(len(data)!=2):
            raise ValueError()
        value = (data[0]<<8) + (data[1])
        max_value = 2**15 - 1
        min_value = -2**15

        if value > max_value:
            return value - 2 * (max_value + 1)
        elif value < min_value:
            return value + 2 * (max_value + 1)
        else:
            return value