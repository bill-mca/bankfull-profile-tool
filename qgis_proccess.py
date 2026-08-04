"""
Model exported as python.
Name : transect sampling
Group : hydxs
With QGIS : 34406
"""

from typing import Any, Optional

from qgis.core import QgsProcessing
from qgis.core import QgsProcessingAlgorithm
from qgis.core import QgsProcessingContext
from qgis.core import QgsProcessingFeedback, QgsProcessingMultiStepFeedback
from qgis.core import QgsProcessingParameterRasterLayer
from qgis.core import QgsProcessingParameterVectorLayer
from qgis.core import QgsProcessingParameterNumber
from qgis.core import QgsProcessingParameterFile
from qgis.core import QgsProcessingParameterFeatureSink
from qgis import processing


class TransectSampling(QgsProcessingAlgorithm):

    def initAlgorithm(self, config: Optional[dict[str, Any]] = None):
        self.addParameter(QgsProcessingParameterRasterLayer('dem', 'dem', defaultValue=None))
        self.addParameter(QgsProcessingParameterVectorLayer('stream_line', 'stream line', types=[QgsProcessing.TypeVectorLine], defaultValue=None))
        self.addParameter(QgsProcessingParameterNumber('transect_spacing', 'Transect spacing', type=QgsProcessingParameterNumber.Double, defaultValue=10))
        self.addParameter(QgsProcessingParameterNumber('width', 'width', type=QgsProcessingParameterNumber.Double, defaultValue=100))
        self.addParameter(QgsProcessingParameterFile('output_directory', 'output directory', behavior=QgsProcessingParameterFile.Folder, fileFilter='All files (*.*)', defaultValue=None))
        self.addParameter(QgsProcessingParameterFeatureSink('Transects', 'transects', type=QgsProcessing.TypeVectorLine, createByDefault=True, defaultValue=None))

    def processAlgorithm(self, parameters: dict[str, Any], context: QgsProcessingContext, model_feedback: QgsProcessingFeedback) -> dict[str, Any]:
        # Use a multi-step feedback, so that individual child algorithm progress reports are adjusted for the
        # overall progress through the model
        feedback = QgsProcessingMultiStepFeedback(7, model_feedback)
        results = {}
        outputs = {}

        # Densify by interval
        alg_params = {
            'INPUT': parameters['stream_line'],
            'INTERVAL': parameters['transect_spacing'],
            'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
        }
        outputs['DensifyByInterval'] = processing.run('native:densifygeometriesgivenaninterval', alg_params, context=context, feedback=feedback, is_child_algorithm=True)

        feedback.setCurrentStep(1)
        if feedback.isCanceled():
            return {}

        # Transect
        alg_params = {
            'ANGLE': 90,
            'INPUT': outputs['DensifyByInterval']['OUTPUT'],
            'LENGTH': parameters['width'],
            'SIDE': 2,  # Both
            'OUTPUT': parameters['Transects']
        }
        outputs['Transect'] = processing.run('native:transect', alg_params, context=context, feedback=feedback, is_child_algorithm=True)
        results['Transects'] = outputs['Transect']['OUTPUT']

        feedback.setCurrentStep(2)
        if feedback.isCanceled():
            return {}

        # Points along geometry
        alg_params = {
            'DISTANCE': 1,
            'END_OFFSET': 0,
            'INPUT': outputs['Transect']['OUTPUT'],
            'START_OFFSET': 0,
            'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
        }
        outputs['PointsAlongGeometry'] = processing.run('native:pointsalonglines', alg_params, context=context, feedback=feedback, is_child_algorithm=True)

        feedback.setCurrentStep(3)
        if feedback.isCanceled():
            return {}

        # Add X/Y fields to layer
        alg_params = {
            'CRS': parameters['stream_line'],
            'INPUT': outputs['PointsAlongGeometry']['OUTPUT'],
            'PREFIX': None,
            'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
        }
        outputs['AddXyFieldsToLayer'] = processing.run('native:addxyfields', alg_params, context=context, feedback=feedback, is_child_algorithm=True)

        feedback.setCurrentStep(4)
        if feedback.isCanceled():
            return {}

        # Drop field(s)
        alg_params = {
            'COLUMN': ['fid','TR_FID','TR_SEGMENT','TR_ANGLE','TR_LENGTH','TR_ORIENT','angle'],
            'INPUT': outputs['AddXyFieldsToLayer']['OUTPUT'],
            'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
        }
        outputs['DropFields'] = processing.run('native:deletecolumn', alg_params, context=context, feedback=feedback, is_child_algorithm=True)

        feedback.setCurrentStep(5)
        if feedback.isCanceled():
            return {}

        # Sample raster values
        alg_params = {
            'COLUMN_PREFIX': 'elev',
            'INPUT': outputs['DropFields']['OUTPUT'],
            'RASTERCOPY': parameters['dem'],
            'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
        }
        outputs['SampleRasterValues'] = processing.run('native:rastersampling', alg_params, context=context, feedback=feedback, is_child_algorithm=True)

        feedback.setCurrentStep(6)
        if feedback.isCanceled():
            return {}

        # Split vector layer
        alg_params = {
            'FIELD': 'TR_ID',
            'FILE_TYPE': 3,  # csv
            'INPUT': outputs['SampleRasterValues']['OUTPUT'],
            'OUTPUT': parameters['output_directory'],
            'PREFIX_FIELD': True,
            'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
        }
        outputs['SplitVectorLayer'] = processing.run('native:splitvectorlayer', alg_params, context=context, feedback=feedback, is_child_algorithm=True)
        return results

    def name(self) -> str:
        return 'transect sampling'

    def displayName(self) -> str:
        return 'transect sampling'

    def group(self) -> str:
        return 'hydxs'

    def groupId(self) -> str:
        return 'hydxs'

    def createInstance(self):
        return self.__class__()
