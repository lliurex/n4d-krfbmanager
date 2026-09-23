import configparser
import os
import random
import string
import shutil
import grp
import pwd

class KrfbManager:
	
	def __init__(self):
		
		self.config_file="/home/%s/.config/krfbrc"
		self.skip_lines=["allowUnattendedAccess","noWallet","unattendedPassword","allowDesktopControl","StatusBar","[MainWindow]"]
		
	#def __init__
	
	def set_krfb_config(self,user,desktop_control,show_status_bar,unattended_password=None):

		if not unattended_password:
			unattended_password="".join(random.sample(string.ascii_letters+string.digits, 10))
			#print(unattended_password)
		
		self.__kill_user_krfb_process(user)
		self.__write_config(user,desktop_control,show_status_bar,unattended_password)
		
		return unattended_password
		
		
	#def set_krfb_config
	
	def __kill_user_krfb_process(self,user):
		
		command="su -c 'killall krfb' %s"
		os.system(command%user)
		
	#def kill_user_krfb_process
	
	def __read_config(self,user):
		
		config_file=self.config_file%user
		
		lines=None
		if os.path.exists(config_file):
			with open(config_file) as f:
				lines=f.readlines()
				
		return lines
		
	#def read_config
	
	def __write_config(self,user,desktop_control,show_status_bar,unattended_password):
		
		config_file=self.config_file%user
		tmp_path=config_file+".tmp"
		
		# lines=self.__read_config(user)
		# lets force clean conf file for now
		lines=None
		
		if lines!=None:

			with open(tmp_path,"w") as f:
				f.write("[MainWindow]\n")
				f.write("StatusBar=")
				f.write("Enabled\n\n" if show_status_bar else "Disabled\n\n")
				for line in lines:
					
					if "[Security]" in line:
						f.write(line)
						f.write("allowUnattendedAccess=true\n")
						f.write("unattendedPassword=%s\n"%self.__obscure_password(unattended_password))
						f.write("noWallet=true\n")
						f.write("allowDesktopControl=%s\n"%"true" if desktop_control else "false")
						continue
					if "=" in line and (line.split("=")[0] in self.skip_lines):
						continue
					
					f.write(line)
		else:
			skel="[MainWindow]\n\
			StatusBar=%s\n\n\
			[FrameBuffer]\n\
			preferredFrameBufferPlugin=pw\n\
			\n\
			[Security]\n\
			allowUnattendedAccess=true\n\
			noWallet=true\n\
			unattendedPassword=%s"%("Enabled" if show_status_bar else "Disabled",self.__obscure_password(unattended_password))
			with open(tmp_path,"w") as f:
				f.write(skel)
				
		os.chmod(tmp_path,0o600)
		uid=pwd.getpwnam(user).pw_uid
		gid=grp.getgrnam("nogroup").gr_gid
		os.chown(tmp_path,uid,gid)
		shutil.move(tmp_path,config_file)
		
	#def write_config
	
	def __obscure_password(self,password):
		return ''.join(chr(0x1001F - ord(c)) for c in password)
		
		
if __name__=="__main__":
	krfb=KrfbManager()
	krfb.set_krfb_config("cless",False,False)
