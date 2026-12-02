import matlab.engine
import dlib
import subprocess
import glob
import os
import shutil
import natsort
import cv2
from tqdm import tqdm
import numpy as np

def getPhase(path, dataset_name, eng):
    if dataset_name == 'CASME_sq':
        sample_freq = 30
        filter_order = 12
    elif dataset_name == 'SAMMLV':
        sample_freq = 200
        filter_order = 74
    # targetdir, filter,sample_freq, filter_order, level
    phase_cos_sin = eng.PhaseExtraction(path, 'low_pass', matlab.single([sample_freq]),
                                                           matlab.int64([filter_order]), matlab.int64([3]), nargout=1)

    # size: phase: 27,27,2,N
    phase_cos_sin = np.asarray(phase_cos_sin)
    return phase_cos_sin

def riesz(dataset_name, output_folder, only_video=None):
    eng = matlab.engine.start_matlab()
    eng.cd(os.path.abspath(os.path.join('preprocess', 'RieszPyramid')), nargout=0)
    dir_output = dataset_name + '/' + output_folder
    if os.path.exists(dir_output) == False:
        os.mkdir(dir_output)

    # video names that already have a saved phase file (e.g. '15_0101disgustingteeth')
    alreadySaved = {os.path.basename(f)[:-len('_node.npy')] for f in glob.glob(dir_output + '/*_node.npy')}
    if (dataset_name == 'CASME_sq'):
        # Save the images into folder 'rawpic_crop'
        for subjectName in tqdm(glob.glob(dataset_name + '/rawpic_crop_aligned_openface/*')):
            # Create new directory for each subject
            dir_crop_sub = dataset_name + '/rawpic_crop_aligned_openface/' + str(os.path.basename(subjectName)) + '/*'
            print('Subject', os.path.basename(subjectName))
            for vid in glob.glob(dir_crop_sub):
                folder = os.path.basename(vid)
                if only_video and folder != only_video:
                    continue
                if folder in alreadySaved:
                    continue
                path = os.path.abspath(os.path.join(vid, folder + '_aligned'))
                phase_cos_sin = getPhase(path, dataset_name, eng) # 27, 27, N
                # saved as <video>_node.npy, the name extraction_preprocess.readPhase loads
                np.save(os.path.join(dir_output, folder + '_node'), phase_cos_sin)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    # e.g. --video 15_0508funnydunkey to process a single video as a test
    parser.add_argument('--video', type=str, default=None)
    args = parser.parse_args()
    # folder name matches what extraction_preprocess.readPhase expects (k = 6)
    riesz('CASME_sq', 'graphData_k6_phase_openface', args.video)