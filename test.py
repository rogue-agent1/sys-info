from sys_info import basic, cpu, disk, network, summary
b = basic()
assert "hostname" in b
assert "platform" in b
c = cpu()
assert c["count"] > 0
d = disk("/")
assert d["total"] > 0
s = summary()
assert "Host:" in s
print("Sys info tests passed")