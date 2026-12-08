import unittest
import numpy as np
import pandas as pd
from pydatview.Tables import Table, TableList
import os



class TestTable(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        d ={'ColA': np.linspace(0,1,100)+1,'ColB': np.random.normal(0,1,100)+0}
        cls.df1 = pd.DataFrame(data=d)
        d ={'ColA': np.linspace(0,1,100)+1,'ColB': np.random.normal(0,1,100)+0}
        cls.df2 = pd.DataFrame(data=d)

        cls.scriptdir = os.path.dirname(__file__)

    def test_table_name(self):
        t1=Table(data=self.df1)
        self.assertEqual(t1.raw_name, 'default')
        # Typically pyDatView adds tables like this:
        #
        #         self.tabList.load_tables_from_files(filenames=filenames, fileformat=fileformat, bAdd=bAdd)
        # 
        #         if len(dfs)>0:
        #             tabs=[Table(df=dfs, name='default', filename=filename, fileformat=F.formatName())]
        #         else:
        #             for k in list(dfs.keys()):
        #                 if len(dfs[k])>0:
        #                     tabs.append(Table(df=dfs[k], name=k, filename=filename, fileformat=F.formatName()))
        # OR
        #    if bAdd:
        #        self.tabList.append(Table(df=df, name=name))
        #    else:
        #        self.tabList = TableList( [Table(df=df, name=name)] )
        #
        # Tools add dfs like this to the GUI:
        #      self.tabList.from_dataframes(dataframes=dfs, names=names, bAdd=bAdd)
        #

    def test_merge(self):

        tab1=Table(data=pd.DataFrame(data={'ID': np.arange(0,3,0.5),'ColA': [10,10.5,11,11.5,12,12.5]}))
        tab2=Table(data=pd.DataFrame(data={'ID': np.arange(1,4),'ColB': [11,12,13]}))
        tablist = TableList([tab1,tab2])
        #
        name, df = tablist.mergeTabs(ICommonColPerTab=[1,1], extrap='nan')
        np.testing.assert_almost_equal(df['ID']   , [0      , 0.5    , 1.0 , 1.5  , 2.0 , 2.5  , 3.0])
        np.testing.assert_almost_equal(df['ColA'] , [10     , 10.5   , 11  , 11.5 , 12  , 12.5 , np.nan] )
        np.testing.assert_almost_equal(df['ColB'] , [np.nan , np.nan , 11  , 11.5 , 12  , 12.5 , 13.0] )
        np.testing.assert_almost_equal(df['Index'], [0,1,2,3,4,5,6])

    def test_vstack(self):
        # Vertical stack
        tab1=Table(data=pd.DataFrame(data={'ID0': np.arange(0,3,0.5),'ColA': [10,10.5,11,11.5,12,12.5]}))
        tab2=Table(data=pd.DataFrame(data={'ID': np.arange(1,4),'ColA': [11,12,13]}))
        tablist = TableList([tab1,tab2])

        # Concatenate keep only the common columns
        name, df = tablist.vstack(commonOnly=True)
        np.testing.assert_almost_equal(df['Index'], [0,1,2,3,4,5,6,7,8])
        np.testing.assert_almost_equal(df['ColA'], np.concatenate((tab1.data['ColA'], tab2.data['ColA'], )))
        np.testing.assert_array_equal(df.columns.values, ['Index','ColA'])


    def test_resample(self):
        tab1=Table(data=pd.DataFrame(data={'BlSpn': [0,1,2],'Chord': [1,2,1]}))
        
        # Test Insertion of new values into table
        icol=1
        opt = {'name': 'Insert', 'param': np.array([0.5, 1.5])}
        df, name_new = tab1.applyResampling(icol, opt, bAdd=True)
        np.testing.assert_almost_equal(df['Index'], [0,1,2,3,4])
        np.testing.assert_almost_equal(df['BlSpn'], [0,0.5,1.0,1.5,2.0])
        np.testing.assert_almost_equal(df['Chord'], [1,1.5,2.0,1.5,1.0])


    def test_load_files_misc_formats(self):
        tablist = TableList()
        files =[
                os.path.join(self.scriptdir,'../example_files/CSVComma.csv'),
                os.path.join(self.scriptdir,'../example_files/HAWCStab2.pwr')
                ]
        # --- First read without fileformats 
        tablist.load_tables_from_files(filenames=files, fileformats=None, bAdd=False)
        #print(tablist.fileformats)

        # --- Test iteration on tablist in passing..
        ffname1=[tab.fileformat.name for tab in tablist]

        # --- Then read with prescribed fileformats 
        fileformats1 = tablist.fileformats
        tablist.load_tables_from_files(filenames=files, fileformats=fileformats1, bAdd=False)
        ffname2 = [ff.name for ff in tablist.fileformats]

        self.assertEqual(ffname1, ffname2)


    def test_change_units(self):
        data = np.ones((1,3)) 
        data[:,0] *= 2*np.pi/60    # rad/s
        data[:,1] *= 2000          # N
        data[:,2] *= 10*np.pi/180  # rad
        df = pd.DataFrame(data=data, columns=['om [rad/s]','F [N]', 'angle_[rad]'])
        tab=Table(data=df)
        tab.changeUnits()
        np.testing.assert_almost_equal(tab.data.values[:,1],[1])
        np.testing.assert_almost_equal(tab.data.values[:,2],[2])
        np.testing.assert_almost_equal(tab.data.values[:,3],[10])
        np.testing.assert_array_equal(tab.columns, ['Index','om [rpm]', 'F [kN]', 'angle_[deg]'])

    def test_renameColumns(self):
        tab = Table.createDummy(n=3, columns=['RtFldCp [-]','B1FldFx [N]', 'angle [rad]'])
        tab.renameColumns(strReplDict={'Aero':'Fld'})
        np.testing.assert_array_equal(tab.columns, ['Index','RtAeroCp [-]', 'B1AeroFx [N]', 'angle [rad]'])

    def test_text_columns(self):
        # Text columns: dates are converted to datetime, other text is flagged as string
        df = pd.DataFrame(data={'Time': ['2024-01-01 00:00:00', '2024-01-01 00:10:00'], 'Status': ['ok', 'gust']})
        tab = Table(data=df)
        _, isString, isDate, _ = tab.getColumn(1)
        self.assertTrue(isDate)
        _, isString, isDate, _ = tab.getColumn(2)
        self.assertTrue(isString)

    def test_from_dataframes_keeps_input(self):
        # Opening DataFrames should leave the caller's DataFrames unchanged
        df = pd.DataFrame(data={'Time': ['2024-01-01 00:00:00', '2024-01-01 00:10:00'], 1: ['idA', 73]}, dtype=object)
        tabList = TableList()
        tabList.from_dataframes(dataframes=[df], names=['df'])
        self.assertEqual(list(df.columns), ['Time', 1])
        self.assertEqual(df['Time'].tolist(), ['2024-01-01 00:00:00', '2024-01-01 00:10:00'])
        self.assertEqual(df[1].tolist(), ['idA', 73])
        np.testing.assert_array_equal(tabList[0].columns, ['Index', 'Time', '1'])

if __name__ == '__main__':
#     TestTable.setUpClass()
#     TestTable().test_merge()
#     TestTable().test_resample()
#     tt= TestTable()
#     tt.test_load_files_misc_formats()
    unittest.main()
