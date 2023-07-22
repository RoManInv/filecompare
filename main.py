import os
import json
from smb.SMBConnection import SMBConnection

__BASE__ = '/'



def main():
    smbconfig = json.load(open('smb.config', 'r'))
    username = smbconfig['username']
    password = smbconfig['password']
    local_machine_name = smbconfig['local_machine_name']
    remote_machine_name = smbconfig['remote_machine_name']
    server_ip = smbconfig['server_ip']
    src_share_name = smbconfig['src_share_name']
    dest_share_name = smbconfig['dest_share_name']
    conn = SMBConnection(username, password, local_machine_name, remote_machine_name, use_ntlm_v2 = True)
    # dest_conn = SMBConnection(username, password, local_machine_name, remote_machine_name, use_ntlm_v2 = True)
    assert conn.connect(server_ip, 139)
    hasdir = True
    currDir = [__BASE__]
    NotMatchFile = []
    while hasdir:
        hasdir = False
        tempdir = []
        for directory in currDir:
            files_src = conn.listPath(src_share_name, directory)
            files_dest = conn.listPath(dest_share_name, directory)
            srcFiles = set()
            for file in files_src:
                if(file.filename in ['.', '..']):
                    continue
                if(file.isDirectory):
                    hasdir = True
                    print(os.path.join(directory, file.filename))
                    tempdir.append(os.path.join(directory, file.filename))
                srcFiles.add(file.filename)
            destFiles = set()
            for file in files_dest:
                if(file.filename in ['.', '..']):
                    continue
                destFiles.add(file.filename)
            notmatchFlag = True
            for fn in srcFiles:
                if(fn not in destFiles):
                    NotMatchFile.append(os.path.join(directory, fn))
                    if(os.path.join(directory, fn) in tempdir):
                        tempdir.remove(os.path.join(directory, fn))
                        print(tempdir)
                    if(notmatchFlag):
                        print("Mismatch found for " + str(fn))
                        notmatchFlag = False
                
                else:
                    print('Match ' + str(fn))
                
        currDir = tempdir

    if(not NotMatchFile):
        print('All files match')
    else:
        print('Mismatch found!')
        for item in NotMatchFile:
            print(item)
    conn.close()

if(__name__ == '__main__'):
    main()