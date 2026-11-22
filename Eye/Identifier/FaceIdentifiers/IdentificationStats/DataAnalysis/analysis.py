from Identifier.FaceIdentifiers.IdentificationStats.DataAnalysis.LbphAnalyzer import LbphAnalyzer
from Identifier.FaceIdentifiers.IdentificationStats.DataAnalysis.MaceAnalyzer import MaceAnalyzer
from Identifier.FaceIdentifiers.IdentificationStats.DataAnalysis.SfaceAnalyzer import SfaceAnalyzer

def open_file(file_path: str):
    with open(file_path, "r") as file:
        content = file.read()
    return content.splitlines()

#LBPH 4x4 680x480
en_LBPH_4x4_680_480 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/LBPH/lbph_4x4_680_480_A.txt")
not_en_LBPH_4x4_680_480 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/LBPH/lbph_4x4_680_480_H.txt")

#LBPH 4x4 1024x768
en_LBPH_4x4_1024_768 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/LBPH/lbph_4x4_1024_768_A.txt")
not_en_LBPH_4x4_1024_768 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/LBPH/lbph_4x4_1024_768_H.txt")

#LBPH 8x8 680x480
en_LBPH_8x8_680_480 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/LBPH/lbph_8x8_680_480_A.txt")
not_en_8x8_LBPH_680_480 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/LBPH/lbph_8x8_680_480_H.txt")

#LBPH 8x8 1024x768
en_LBPH_8x8_1024_768 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/LBPH/lbph_8x8_1024_768_A.txt")
not_en_LBPH_8x8_1024_768 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/LBPH/lbph_8x8_1024_768_H.txt")

#Mace 680x480
en_MACE_680_480 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/MACE/mace_680_480_A.txt")
not_en_MACE_680_480 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/MACE/mace_680_480_H.txt")

#Mace 1024x768
en_MACE_1024_768 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/MACE/mace_1024_768_A.txt")
not_en_MACE_1024_768 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/MACE/mace_1024_768_H.txt")

#SFace 680x480
en_SFace_680_480 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/SFACE/sface_680_480_A.txt")
not_en_SFace_680_480 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/SFACE/sface_680_480_H.txt")

#SFace 1024x768
en_SFace_1024_768 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/SFACE/sface_1024_768_A.txt")
not_en_SFace_1024_768 = open_file("/home/andrevi/Desktop/FollowBot2/Eye/Identifier/FaceIdentifiers/IdentificationStats/SFACE/sface_1024_768_H.txt")

lbph = LbphAnalyzer()
mace = MaceAnalyzer()
sface = SfaceAnalyzer()

lbph_4x4_680_result = lbph.analyze(en_LBPH_4x4_680_480, not_en_LBPH_4x4_680_480)
lbph_4x4_1024_result = lbph.analyze(en_LBPH_4x4_1024_768, not_en_LBPH_4x4_1024_768)
lbph_8x8_680_result = lbph.analyze(en_LBPH_8x8_680_480, not_en_8x8_LBPH_680_480)
lbph_8x8_1024_result = lbph.analyze(en_LBPH_8x8_1024_768, not_en_LBPH_8x8_1024_768)

mace_680_result = mace.analyze(en_MACE_680_480, not_en_MACE_680_480)
mace_1024_result = mace.analyze(en_MACE_1024_768, not_en_MACE_1024_768)

sface_680_result = sface.analyze(en_SFace_680_480, not_en_SFace_680_480)
sface_1024_result = sface.analyze(en_SFace_1024_768, not_en_SFace_1024_768)

print(f"LBPH results:\n"
      f"\t4x4 with 680x480 resolution:\n"
      f"\t\t{lbph_4x4_680_result}\n"
      f"\t4x4 with 1024x768 resolution:\n"
      f"\t\t{lbph_4x4_1024_result}\n"
      f"\t8x8 with 680x480 resolution:\n"
      f"\t\t{lbph_8x8_680_result}\n"
      f"\t8x8 with 1024x768 resolution:\n"
      f"\t\t{lbph_8x8_1024_result}\n\n"

      f"MACE results:\n"
      f"\t680x480 resolution:\n"
      f"\t\t{mace_680_result}\n"
      f"\t1024x768 resolution:\n"
      f"\t\t{mace_1024_result}\n\n"

      f"SFace results:\n"
      f"\t680x480 resolution:\n"
      f"\t\t{sface_680_result}\n"
      f"\t1024x768 resolution:\n"
      f"\t\t{sface_1024_result}")